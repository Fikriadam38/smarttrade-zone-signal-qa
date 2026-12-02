import { calculatePivotPoints } from '../../src/core/smc.js';

export default async function handler(req, res) {
  res.setHeader('Access-Control-Allow-Origin', '*');
  res.setHeader('Access-Control-Allow-Methods', 'GET, OPTIONS');
  res.setHeader('Content-Type', 'application/json');

  if (req.method === 'OPTIONS') {
    return res.status(200).end();
  }

  if (req.method !== 'GET') {
    return res.status(405).json({ status: 'error', error: 'Method Not Allowed. Gunakan GET.' });
  }

  const { high, low, close } = req.query || {};
  const result = calculatePivotPoints(high, low, close);

  if (!result.valid) {
    return res.status(400).json({
      status: 'error',
      error: result.error
    });
  }

  return res.status(200).json({
    status: 'success',
    symbol: (req.query?.symbol || 'XAUUSD').toUpperCase(),
    data: result
  });
}
