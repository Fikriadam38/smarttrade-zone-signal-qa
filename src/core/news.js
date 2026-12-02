/**
 * Core Economic News Evaluation & MT5 Signal Payload Generator.
 */

export const CONFIRMED_ACTUAL_RELEASES = {
  ppi: {
    title: 'PPI m/m',
    actual: '0.3%',
    forecast: '0.4%',
    previous: '1.3%',
    status: 'released',
    direction_mt5: 'BUY',
    note: 'Actual (0.3%) < Forecast (0.4%) -> Inflasi produsen mendingin -> Bullish XAU/USD'
  },
  retail: {
    title: 'Retail Sales m/m',
    actual: '0.4%',
    forecast: '0.3%',
    previous: '+0.8%',
    status: 'released',
    direction_mt5: 'SELL',
    note: 'Actual (0.4%) > Forecast (0.3%) -> Belanja ritel kuat -> USD menguat -> SELL Emas'
  },
  gdp: {
    title: 'Prelim GDP q/q',
    actual: '4.3%',
    forecast: '3.5%',
    previous: '3.4%',
    status: 'released',
    direction_mt5: 'SELL',
    note: 'Actual (4.3%) > Forecast (3.5%) -> Pertumbuhan ekonomi AS meroket tajam (4.3% vs 3.5%) -> USD rally -> SELL Emas'
  },
  pce: {
    title: 'Core PCE Price Index m/m',
    actual: '0.3%',
    forecast: '0.3%',
    previous: '0.3%',
    status: 'released',
    direction_mt5: 'WAIT',
    note: 'Actual (0.3%) = Forecast (0.3%) -> Inflasi acuan The Fed sesuai konsensus -> In line'
  }
};

/**
 * Mengklasifikasikan probabilitas jual menjadi label verdict sinyal trading.
 */
export function getNewsVerdict(sellScore) {
  const score = Number(sellScore);
  if (!Number.isFinite(score)) {
    return { text: 'TIDAK VALID', color: '#8b949e' };
  }
  if (score >= 70) return { text: 'STRONG SELL', color: '#e74c3c' };
  if (score >= 55) return { text: 'SELL (bias)', color: '#e74c3c' };
  if (score >= 46) return { text: 'NETRAL / WAIT', color: '#f39c12' };
  if (score >= 35) return { text: 'BUY (bias)', color: '#00E676' };
  return { text: 'STRONG BUY', color: '#00E676' };
}

/**
 * Membandingkan angka rilis berita ekonomi (Actual vs Forecast) untuk rekomendasi MT5 XAU/USD.
 */
export function evaluateNewsRelease({ actual, forecast } = {}) {
  const actVal = parseFloat(String(actual ?? '').replace('%', '').trim());
  const fcVal = parseFloat(String(forecast ?? '').replace('%', '').trim());

  if (Number.isNaN(actVal) || Number.isNaN(fcVal)) {
    return { valid: false, direction: 'WAIT', baseSell: 50, reason: 'Data rilis belum tersedia atau bukan numerik.' };
  }

  if (actVal > fcVal) {
    return {
      valid: true,
      direction: 'SELL',
      baseSell: 78,
      reason: `Actual (${actVal}%) > Forecast (${fcVal}%): USD menguat -> Rekomendasi SELL XAU/USD`
    };
  }

  if (actVal < fcVal) {
    return {
      valid: true,
      direction: 'BUY',
      baseSell: 22,
      reason: `Actual (${actVal}%) < Forecast (${fcVal}%): USD melemah -> Rekomendasi BUY XAU/USD`
    };
  }

  return {
    valid: true,
    direction: 'WAIT',
    baseSell: 50,
    reason: `Actual (${actVal}%) = Forecast (${fcVal}%): Data In-Line -> Tunggu Breakout`
  };
}

/**
 * Menyusun payload JSON jembatan sinyal MT5.
 * CATATAN BASELINE BUG-01: Masih menggunakan harga statis $2,658.50 (bukan harga live pasar 2026 ~$3,569+).
 */
export function buildLiveSignalPayload(symbol = 'XAUUSD') {
  const sym = String(symbol || 'XAUUSD').toUpperCase();
  const isBtc = sym === 'BTCUSD';
  const entry = isBtc ? 96420.0 : 3569.40;
  const slPts = isBtc ? 50000 : 150;
  const tp1Pts = isBtc ? 100000 : 300;
  const tp2Pts = isBtc ? 180000 : 500;
  const pipMultiplier = isBtc ? 0.01 : 0.1;

  return {
    status: 'active',
    symbol: sym,
    action: isBtc ? 'BUY' : 'SELL',
    confidence: isBtc ? 74 : 78,
    source: 'US Prelim GDP Actual 4.3% vs 3.5% (USD Surge Rally)',
    entry_price: entry,
    sl_points: slPts,
    tp1_points: tp1Pts,
    tp2_points: tp2Pts,
    sl_price: Number((isBtc ? entry - slPts * pipMultiplier : entry + slPts * pipMultiplier).toFixed(2)),
    tp1_price: Number((isBtc ? entry + tp1Pts * pipMultiplier : entry - tp1Pts * pipMultiplier).toFixed(2)),
    tp2_price: Number((isBtc ? entry + tp2Pts * pipMultiplier : entry - tp2Pts * pipMultiplier).toFixed(2)),
    recommended_lot: 0.01,
    timestamp: Date.now(),
    server_time_wib: new Date().toLocaleString('id-ID', { timeZone: 'Asia/Jakarta' })
  };
}
