export default async function handler(req, res) {
  const ticker = req.query.ticker || 'OANDA:XAUUSD';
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
      body: JSON.stringify({ "symbols": {"tickers": [ticker]}, "columns": ["close"] })
    });
    const data = await response.json();
    res.status(200).json(data);
  } catch (error) {
    res.status(500).json({ error: error.message });
  }
}
