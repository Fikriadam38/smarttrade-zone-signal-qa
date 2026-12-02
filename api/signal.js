import { buildLiveSignalPayload } from '../src/core/news.js';

// Vercel Serverless Function: Dedicated MT5 Signal Bridge API
// Endpoint: https://smarttradezonesignal.vercel.app/api/signal

export default async function handler(req, res) {
  res.setHeader('Access-Control-Allow-Origin', '*');
  res.setHeader('Access-Control-Allow-Methods', 'GET, OPTIONS');
  res.setHeader('Content-Type', 'application/json');

  if (req.method === 'OPTIONS') {
    return res.status(200).end();
  }

  const symbol = (req.query?.symbol || 'XAUUSD').toUpperCase();
  const liveSignal = buildLiveSignalPayload(symbol);
  return res.status(200).json(liveSignal);
}
