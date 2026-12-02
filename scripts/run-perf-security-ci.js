import fs from 'node:fs';
import path from 'node:path';
import { performance } from 'node:perf_hooks';
import { execFileSync } from 'node:child_process';
import { createStagingServer } from '../server/staging-server.js';
import { resetTestUsers } from '../src/core/auth.js';

const PORT = 3100;
const BASE_URL = `http://127.0.0.1:${PORT}`;
const OUT_DIR = path.resolve('reports/perf');
fs.mkdirSync(OUT_DIR, { recursive: true });

function percentile(sorted, p) {
  if (!sorted.length) return 0;
  const idx = Math.min(sorted.length - 1, Math.ceil((p / 100) * sorted.length) - 1);
  return Number(sorted[idx].toFixed(2));
}

async function timedRequest(url, options = {}) {
  const start = performance.now();
  try {
    const res = await fetch(url, options);
    await res.text();
    const ms = performance.now() - start;
    return { ok: res.ok, status: res.status, ms };
  } catch (err) {
    const ms = performance.now() - start;
    return { ok: false, status: 0, ms, error: err.message };
  }
}

async function runNodeLoadBenchmark(vus = 20, iterationsPerVu = 15) {
  const endpoints = [
    { name: 'GET /api/health', url: `${BASE_URL}/api/health`, options: { method: 'GET' } },
    { name: 'GET /api/signal', url: `${BASE_URL}/api/signal?symbol=XAUUSD`, options: { method: 'GET' } },
    { name: 'GET /api/calendar', url: `${BASE_URL}/api/calendar`, options: { method: 'GET' } },
    {
      name: 'POST /api/risk/calculate',
      url: `${BASE_URL}/api/risk/calculate`,
      options: {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ balance: 1000, riskPct: 2, slPips: 100, instrument: 'xau' })
      }
    },
    {
      name: 'POST /api/smc/analyze',
      url: `${BASE_URL}/api/smc/analyze`,
      options: {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          asset: 'xau',
          livePrice: 3569.4,
          candles: [
            { open: 3550, high: 3554, low: 3548, close: 3552, time: '09:00' },
            { open: 3552, high: 3562, low: 3551, close: 3560, time: '09:05' },
            { open: 3560, high: 3560, low: 3544, close: 3546, time: '09:10' },
            { open: 3546, high: 3566, low: 3545, close: 3564, time: '09:15' },
            { open: 3564, high: 3574, low: 3561, close: 3570, time: '09:20' },
            { open: 3570, high: 3571, low: 3555, close: 3565, time: '09:25' }
          ]
        })
      }
    }
  ];

  const resultsByEndpoint = Object.fromEntries(endpoints.map((e) => [e.name, []]));
  const allLatencies = [];
  let totalFailures = 0;

  const t0 = performance.now();
  await Promise.all(
    Array.from({ length: vus }, async () => {
      for (let i = 0; i < iterationsPerVu; i++) {
        for (const ep of endpoints) {
          const r = await timedRequest(ep.url, ep.options);
          resultsByEndpoint[ep.name].push(r);
          allLatencies.push(r.ms);
          if (!r.ok) totalFailures++;
        }
      }
    })
  );
  const totalWallMs = performance.now() - t0;

  const summarize = (arr) => {
    const sorted = [...arr].sort((a, b) => a - b);
    const sum = sorted.reduce((acc, v) => acc + v, 0);
    return {
      count: sorted.length,
      minMs: Number(sorted[0].toFixed(2)),
      avgMs: Number((sum / sorted.length).toFixed(2)),
      p50Ms: percentile(sorted, 50),
      p90Ms: percentile(sorted, 90),
      p95Ms: percentile(sorted, 95),
      p99Ms: percentile(sorted, 99),
      maxMs: Number(sorted[sorted.length - 1].toFixed(2))
    };
  };

  const perEndpoint = {};
  for (const [name, list] of Object.entries(resultsByEndpoint)) {
    const s = summarize(list.map((x) => x.ms));
    s.failures = list.filter((x) => !x.ok).length;
    perEndpoint[name] = s;
  }

  return {
    tool: 'Node Concurrent Load Runner (k6-parity scenario)',
    vus,
    iterationsPerVu,
    totalRequests: allLatencies.length,
    totalFailures,
    errorRatePct: Number(((totalFailures / allLatencies.length) * 100).toFixed(2)),
    totalDurationMs: Number(totalWallMs.toFixed(2)),
    throughputRps: Number((allLatencies.length / (totalWallMs / 1000)).toFixed(2)),
    overall: summarize(allLatencies),
    perEndpoint
  };
}

async function runSecurityBaselineChecks() {
  const checks = [];

  // SEC-01: Auth Profile without Bearer token -> must be 401
  const noAuth = await fetch(`${BASE_URL}/api/auth/profile`);
  checks.push({
    id: 'SEC-01',
    title: 'Broken Access Control Guard (/api/auth/profile tanpa token)',
    expected: 401,
    actual: noAuth.status,
    passed: noAuth.status === 401
  });

  // SEC-02: Method Tampering -> POST /api/signal must be 405
  const badMethod = await fetch(`${BASE_URL}/api/signal`, { method: 'POST' });
  checks.push({
    id: 'SEC-02',
    title: 'HTTP Method Enforcement (POST /api/signal)',
    expected: 405,
    actual: badMethod.status,
    passed: badMethod.status === 405
  });

  // SEC-03: Proxy SSRF / Whitelist Validation
  const ssrfProbe = await fetch(`${BASE_URL}/api/proxy?ticker=http://169.254.169.254/latest/meta-data`);
  checks.push({
    id: 'SEC-03',
    title: 'SSRF & Ticker Whitelist Guard (/api/proxy)',
    expected: 400,
    actual: ssrfProbe.status,
    passed: ssrfProbe.status === 400
  });

  // SEC-04: Auth SQL/XSS Injection Payload in Login Email & Stack Trace Leak Check
  const sqliProbe = await fetch(`${BASE_URL}/api/auth/login`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ email: "' OR 1=1--", password: '<script>alert(1)</script>' })
  });
  const sqliBody = await sqliProbe.text();
  checks.push({
    id: 'SEC-04',
    title: 'Injection & Stack-Trace Leak Guard (/api/auth/login)',
    expected: 'status 4xx without stack trace',
    actual: `status ${sqliProbe.status}, hasStack=${sqliBody.includes('node:internal') || sqliBody.includes('at handler')}`,
    passed: sqliProbe.status >= 400 && sqliProbe.status < 500 && !sqliBody.includes('at handler')
  });

  // SEC-05: CORS Header & Content-Type Check on /api/health
  const hdrRes = await fetch(`${BASE_URL}/api/health`);
  const ct = hdrRes.headers.get('content-type') || '';
  const acao = hdrRes.headers.get('access-control-allow-origin') || '';
  checks.push({
    id: 'SEC-05',
    title: 'HTTP Security/API Headers (Content-Type JSON & CORS)',
    expected: 'application/json & CORS header present',
    actual: `ct=${ct}, acao=${acao}`,
    passed: ct.includes('application/json') && Boolean(acao)
  });

  return checks;
}

async function main() {
  process.env.STAGING_OFFLINE_MOCK = '1';
  resetTestUsers();
  const server = createStagingServer();
  await new Promise((resolve) => server.listen(PORT, '127.0.0.1', resolve));

  let k6Available = false;
  try {
    execFileSync('k6', ['version'], { stdio: 'ignore' });
    k6Available = true;
  } catch {
    k6Available = false;
  }

  try {
    console.log(`Staging Server active at ${BASE_URL} (k6 installed: ${k6Available})`);
    const perf = await runNodeLoadBenchmark(20, 15);
    const sec = await runSecurityBaselineChecks();

    const report = {
      executedAt: new Date().toISOString(),
      environment: BASE_URL,
      k6ScriptPath: 'tests/perf/k6-load-test.js',
      k6BinaryDetected: k6Available,
      performance: perf,
      securityBaseline: {
        totalChecks: sec.length,
        passedChecks: sec.filter((c) => c.passed).length,
        failedChecks: sec.filter((c) => !c.passed).length,
        checks: sec
      }
    };

    fs.writeFileSync(path.join(OUT_DIR, 'perf-security-summary.json'), JSON.stringify(report, null, 2));
    console.log('\n=== BONUS PERFORMANCE BENCHMARK SUMMARY ===');
    console.log(`Total Requests : ${perf.totalRequests} (${perf.vus} VUs x ${perf.iterationsPerVu} iters x 5 endpoints)`);
    console.log(`Throughput     : ${perf.throughputRps} req/s`);
    console.log(`Error Rate     : ${perf.errorRatePct}% (${perf.totalFailures} failures)`);
    console.log(`Latency (ms)   : min=${perf.overall.minMs} | avg=${perf.overall.avgMs} | p50=${perf.overall.p50Ms} | p95=${perf.overall.p95Ms} | max=${perf.overall.maxMs}`);
    console.log('\n=== BASELINE SECURITY SCAN SUMMARY ===');
    for (const c of sec) {
      console.log(`[${c.passed ? 'PASS' : 'FAIL'}] ${c.id}: ${c.title} (actual=${c.actual})`);
    }

    if (perf.totalFailures > 0 || sec.some((c) => !c.passed)) {
      process.exitCode = 1;
    }
  } finally {
    server.close();
  }
}

main().catch((e) => {
  console.error(e);
  process.exit(1);
});
