import http from 'node:http';
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

import healthHandler from '../api/health.js';
import registerHandler from '../api/auth/register.js';
import loginHandler from '../api/auth/login.js';
import profileHandler from '../api/auth/profile.js';
import signalHandler from '../api/signal.js';
import smcAnalyzeHandler from '../api/smc/analyze.js';
import riskCalculateHandler from '../api/risk/calculate.js';
import marketPivotHandler from '../api/market/pivot.js';
import calendarHandler from '../api/calendar.js';
import proxyHandler from '../api/proxy.js';
import assetlinksHandler from '../api/assetlinks.js';

const __filename = fileURLToPath(import.meta.url);
const __dirname = path.dirname(__filename);
const ROOT_DIR = path.resolve(__dirname, '..');

const API_ROUTES = {
  '/api/health': healthHandler,
  '/api/auth/register': registerHandler,
  '/api/auth/login': loginHandler,
  '/api/auth/profile': profileHandler,
  '/api/signal': signalHandler,
  '/api/smc/analyze': smcAnalyzeHandler,
  '/api/risk/calculate': riskCalculateHandler,
  '/api/market/pivot': marketPivotHandler,
  '/api/calendar': calendarHandler,
  '/api/proxy': proxyHandler,
  '/.well-known/assetlinks.json': assetlinksHandler
};

const MIME_TYPES = {
  '.html': 'text/html; charset=utf-8',
  '.js': 'application/javascript; charset=utf-8',
  '.css': 'text/css; charset=utf-8',
  '.json': 'application/json; charset=utf-8',
  '.png': 'image/png',
  '.svg': 'image/svg+xml'
};

function readJsonBody(req) {
  return new Promise((resolve) => {
    const chunks = [];
    req.on('data', (c) => chunks.push(c));
    req.on('end', () => {
      const raw = Buffer.concat(chunks).toString('utf8').trim();
      if (!raw) return resolve({});
      try {
        resolve(JSON.parse(raw));
      } catch {
        resolve({ __invalidJson: true });
      }
    });
    req.on('error', () => resolve({}));
  });
}

function enhanceResponse(res) {
  res.status = (code) => {
    res.statusCode = code;
    return res;
  };
  res.json = (obj) => {
    if (!res.headersSent) {
      res.setHeader('Content-Type', 'application/json; charset=utf-8');
    }
    res.end(JSON.stringify(obj));
    return res;
  };
  return res;
}

export function createStagingServer() {
  return http.createServer(async (req, res) => {
    const url = new URL(req.url || '/', 'http://localhost');
    const pathname = url.pathname;
    const enhancedRes = enhanceResponse(res);

    if (API_ROUTES[pathname]) {
      req.query = Object.fromEntries(url.searchParams.entries());
      if (['POST', 'PUT', 'PATCH'].includes(req.method)) {
        req.body = await readJsonBody(req);
        if (req.body && req.body.__invalidJson) {
          return enhancedRes.status(400).json({ status: 'error', error: 'Payload JSON tidak valid.' });
        }
      } else {
        req.body = {};
      }
      try {
        await API_ROUTES[pathname](req, enhancedRes);
      } catch (err) {
        if (!enhancedRes.writableEnded) {
          enhancedRes.status(500).json({ status: 'error', error: err.message });
        }
      }
      return;
    }

    if (pathname.startsWith('/api/')) {
      return enhancedRes.status(404).json({ status: 'error', error: `Endpoint ${pathname} tidak ditemukan.` });
    }

    // Serve static files cleanly for browser UI & E2E testing
    const relPath = pathname === '/' ? 'index.html' : pathname.replace(/^\/+/, '');
    const safePath = path.normalize(path.join(ROOT_DIR, relPath));
    if (!safePath.startsWith(ROOT_DIR) || !fs.existsSync(safePath) || fs.statSync(safePath).isDirectory()) {
      res.statusCode = 404;
      res.end('Not Found');
      return;
    }
    const ext = path.extname(safePath);
    res.setHeader('Content-Type', MIME_TYPES[ext] || 'application/octet-stream');
    if (relPath === 'index.html' && process.env.STAGING_OFFLINE_MOCK === '1' && url.searchParams.has('qaView')) {
      const qaView = url.searchParams.get('qaView');
      let html = fs.readFileSync(safePath, 'utf8');
      const qaHook = `<script>window.addEventListener('load',()=>{setTimeout(()=>{
        if('${qaView}'==='login'){localStorage.removeItem('smartTradeUser');checkLoginStatus();document.getElementById('login-name').value='Fikri Adam';document.getElementById('login-password').value='abc12';handleLogin();}
        else if('${qaView}'==='signal'){localStorage.setItem('smartTradeUser','Fikri Adam');checkLoginStatus();document.querySelector('[data-target="signal"]').click();setTimeout(()=>{const bc=document.getElementById('btc-card');if(bc)bc.scrollIntoView({block:'center'});},1400);}
        else if('${qaView}'==='analysis'){localStorage.setItem('smartTradeUser','Fikri Adam');checkLoginStatus();document.querySelector('[data-target="analysis"]').click();setTimeout(()=>{document.getElementById('calc-balance').value='10';document.getElementById('calc-risk').value='1';document.getElementById('calc-sl').value='100';calculateRisk();const cr=document.getElementById('calc-result');if(cr)cr.scrollIntoView({block:'center'});},1400);}
        else if('${qaView}'==='riwayat'){localStorage.setItem('smartTradeUser','Fikri Adam');localStorage.removeItem('smartTradeSignalHistory_v2');checkLoginStatus();document.querySelector('[data-target="home"]').click();openModal('modal-riwayat');const mo=document.getElementById('modal-riwayat');if(mo){mo.style.animation='none';mo.style.opacity='1';}const mc=document.querySelector('#modal-riwayat .modal-content');if(mc){mc.style.animation='none';mc.style.transform='none';}}
      },800);});</script>`;
      html = html.replace('</body>', `${qaHook}</body>`);
      return res.end(html);
    }
    fs.createReadStream(safePath).pipe(res);
  });
}

// Jalankan server bila dipanggil langsung via CLI
if (process.argv[1] && path.resolve(process.argv[1]) === path.resolve(__filename)) {
  const port = Number(process.env.PORT || 3100);
  if (!process.env.STAGING_OFFLINE_MOCK) {
    process.env.STAGING_OFFLINE_MOCK = '1';
  }
  const server = createStagingServer();
  server.listen(port, '127.0.0.1', () => {
    console.log(`SmartTrade Staging Server running at http://127.0.0.1:${port}`);
  });
}
