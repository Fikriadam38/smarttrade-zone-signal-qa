export default function handler(req, res) {
  res.setHeader('Access-Control-Allow-Origin', '*');
  res.setHeader('Content-Type', 'application/json');

  if (req.method !== 'GET') {
    return res.status(405).json({ status: 'error', error: 'Method Not Allowed. Gunakan GET.' });
  }

  return res.status(200).json({
    status: 'ok',
    service: 'SmartTrade Zone Signal API',
    version: '2.1.0',
    environment: process.env.NODE_ENV || 'staging',
    modules: ['auth', 'signals-smc', 'risk-market'],
    endpointsCount: 10,
    timestamp: new Date().toISOString()
  });
}
