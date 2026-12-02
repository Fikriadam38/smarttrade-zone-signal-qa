import { registerTestUser } from '../../src/core/auth.js';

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
  const result = registerTestUser(body);

  if (!result.ok) {
    return res.status(result.status).json({
      status: 'error',
      error: result.error
    });
  }

  return res.status(201).json({
    status: 'success',
    message: 'Akun staging berhasil didaftarkan.',
    data: result.user
  });
}
