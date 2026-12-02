const ALLOWED_TICKERS = new Set(['OANDA:XAUUSD', 'BINANCE:BTCUSDT']);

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

  const ticker = String(req.query?.ticker || 'OANDA:XAUUSD').trim().toUpperCase();
  if (!ALLOWED_TICKERS.has(ticker)) {
    return res.status(400).json({
      status: 'error',
      error: `Ticker '${ticker}' tidak terdaftar dalam whitelist (OANDA:XAUUSD, BINANCE:BTCUSDT).`
    });
  }

  if (process.env.STAGING_OFFLINE_MOCK === '1') {
    const prices = {
      'OANDA:XAUUSD': 3569.40,
      'BINANCE:BTCUSDT': 96420.00
    };
    const val = prices[ticker];
    return res.status(200).json({
      totalCount: val ? 1 : 0,
      data: val ? [{ s: ticker, d: [val] }] : []
    });
  }

  const url = ticker.includes('XAU') ? 'https://scanner.tradingview.com/cfd/scan' : 'https://scanner.tradingview.com/crypto/scan';
  try {
    const response = await fetch(url, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ symbols: { tickers: [ticker] }, columns: ['close'] })
    });
    if (!response.ok) {
      return res.status(502).json({ status: 'error', error: `Upstream feed error HTTP ${response.status}` });
    }
    const data = await response.json();
    return res.status(200).json(data);
  } catch (error) {
    return res.status(500).json({ status: 'error', error: error.message });
  }
}
