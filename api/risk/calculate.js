import { calculateRiskParams } from '../../src/core/risk.js';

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
  const result = calculateRiskParams(body);

  if (!result.valid) {
    return res.status(400).json({
      status: 'error',
      error: result.error
    });
  }

  return res.status(200).json({
    status: 'success',
    data: result
  });
}
