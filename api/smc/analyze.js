import { analyzeSMC } from '../../src/core/smc.js';

export default async function handler(req, res) {
  res.setHeader('Access-Control-Allow-Origin', '*');
  res.setHeader('Access-Control-Allow-Methods', 'POST, OPTIONS');
  res.setHeader('Content-Type', 'application/json');

  if (req.method === 'OPTIONS') {
    return res.status(200).end();
  }

  if (req.method !== 'POST') {
    return res.status(405).json({ status: 'error', error: 'Method Not Allowed. Gunakan POST.' });
  }

  const body = typeof req.body === 'object' && req.body !== null ? req.body : {};
  const symbol = body.symbol || 'XAUUSD';
  const livePrice = Number(body.livePrice);
  const candles = body.candles;

  if (!Number.isFinite(livePrice) || livePrice <= 0) {
    return res.status(400).json({ status: 'error', error: 'Parameter livePrice wajib bernilai positif.' });
  }

  if (!Array.isArray(candles)) {
    return res.status(400).json({ status: 'error', error: 'Parameter candles harus berupa array OHLC.' });
  }

  if (candles.length < 5) {
    return res.status(422).json({
      status: 'error',
      error: `Minimal 5 candle diperlukan untuk analisis SMC (diterima ${candles.length}).`
    });
  }

  const result = analyzeSMC(symbol, livePrice, candles);
  return res.status(200).json({
    status: 'success',
    data: result
  });
}
