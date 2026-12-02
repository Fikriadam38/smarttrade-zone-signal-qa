import { verifyAuthToken } from '../../src/core/auth.js';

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

  const authHeader = req.headers?.authorization || req.headers?.Authorization;
  const check = verifyAuthToken(authHeader);

  if (!check.valid) {
    return res.status(check.status).json({
      status: 'error',
      error: check.error
    });
  }

  // Simulasi role-based guard: adminOnly query parameter membutuhkan role admin
  if (req.query?.adminOnly === 'true' && check.payload.role !== 'admin') {
    return res.status(403).json({
      status: 'error',
      error: 'Akses ditolak (403 Forbidden). Fitur khusus administrator.'
    });
  }

  return res.status(200).json({
    status: 'success',
    data: {
      id: check.payload.sub,
      fullName: check.payload.fullName,
      email: check.payload.email,
      role: check.payload.role,
      tier: check.payload.tier
    }
  });
}
