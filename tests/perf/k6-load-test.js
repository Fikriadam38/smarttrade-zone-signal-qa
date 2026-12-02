import http from 'k6/http';
import { check, sleep } from 'k6';

export const options = {
  stages: [
    { duration: '10s', target: 10 },
    { duration: '20s', target: 25 },
    { duration: '10s', target: 0 }
  ],
  thresholds: {
    http_req_duration: ['p(95)<200'],
    http_req_failed: ['rate<0.01']
  }
};

const BASE_URL = __ENV.STAGING_BASE_URL || 'http://127.0.0.1:3100';

export default function () {
  const healthRes = http.get(`${BASE_URL}/api/health`);
  check(healthRes, { 'health 200': (r) => r.status === 200 });

  const signalRes = http.get(`${BASE_URL}/api/signal?symbol=XAUUSD`);
  check(signalRes, { 'signal 200': (r) => r.status === 200 });

  const calRes = http.get(`${BASE_URL}/api/calendar`);
  check(calRes, { 'calendar 200': (r) => r.status === 200 });

  const riskRes = http.post(
    `${BASE_URL}/api/risk/calculate`,
    JSON.stringify({ balance: 1000, riskPct: 2, slPips: 100, instrument: 'xau' }),
    { headers: { 'Content-Type': 'application/json' } }
  );
  check(riskRes, { 'risk 200': (r) => r.status === 200 });

  sleep(0.2);
}
