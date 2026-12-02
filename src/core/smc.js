/**
 * Core Engine Smart Money Concepts (SMC), Pivot Point & Signal Lifecycle.
 */

/**
 * Mendeteksi titik Swing High dan Swing Low dari larik candlestick OHLC.
 */
export function findSwingPoints(candles) {
  const swingHighs = [];
  const swingLows = [];

  if (!Array.isArray(candles) || candles.length < 3) {
    return { swingHighs, swingLows };
  }

  for (let i = 1; i < candles.length - 1; i++) {
    const prev = candles[i - 1];
    const curr = candles[i];
    const next = candles[i + 1];

    if (curr.high > prev.high && curr.high > next.high) {
      swingHighs.push({ price: curr.high, index: i });
    }
    if (curr.low < prev.low && curr.low < next.low) {
      swingLows.push({ price: curr.low, index: i });
    }
  }

  return { swingHighs, swingLows };
}

/**
 * Menganalisis struktur pasar Smart Money Concepts (BOS, CHoCH, Order Block).
 */
export function analyzeSMC(asset, livePrice, candles) {
  if (!Array.isArray(candles) || candles.length < 5) {
    return {
      trend: 'ANALYZING',
      pattern: 'Mengumpulkan data candle...',
      confidence: 0,
      signal: null,
      orderBlock: null
    };
  }

  const { swingHighs, swingLows } = findSwingPoints(candles);
  let trend = 'SIDEWAYS';
  let pattern = '';
  let confidence = 0;
  let smcSignal = null;
  let orderBlockZone = null;

  if (swingHighs.length >= 2 && swingLows.length >= 2) {
    const lastSH = swingHighs[swingHighs.length - 1];
    const prevSH = swingHighs[swingHighs.length - 2];
    const lastSL = swingLows[swingLows.length - 1];
    const prevSL = swingLows[swingLows.length - 2];

    const isHH = lastSH.price > prevSH.price;
    const isHL = lastSL.price > prevSL.price;
    const isLH = lastSH.price < prevSH.price;
    const isLL = lastSL.price < prevSL.price;

    if (isHH && isHL) {
      trend = 'BULLISH';
      if (livePrice > lastSH.price) {
        pattern = 'BOS Bullish — Harga menembus struktur High, tren naik terkonfirmasi!';
        confidence = 90;
        smcSignal = 'BUY';
        for (let i = lastSH.index; i >= 0; i--) {
          if (candles[i].close < candles[i].open) {
            orderBlockZone = { high: candles[i].high, low: candles[i].low };
            break;
          }
        }
      } else {
        pattern = `Struktur Bullish (HH+HL) — Menunggu BOS di ${lastSH.price.toFixed(2)}`;
        confidence = 70;
        smcSignal = 'BUY';
      }
    } else if (isLL && isLH) {
      trend = 'BEARISH';
      if (livePrice < lastSL.price) {
        pattern = 'BOS Bearish — Harga menembus struktur Low, tren turun terkonfirmasi!';
        confidence = 90;
        smcSignal = 'SELL';
        for (let i = lastSL.index; i >= 0; i--) {
          if (candles[i].close > candles[i].open) {
            orderBlockZone = { high: candles[i].high, low: candles[i].low };
            break;
          }
        }
      } else {
        pattern = `Struktur Bearish (LL+LH) — Menunggu BOS di ${lastSL.price.toFixed(2)}`;
        confidence = 70;
        smcSignal = 'SELL';
      }
    } else if (isHH && isLL) {
      pattern = 'Volatilitas tinggi — Menunggu konfirmasi arah';
      confidence = 50;
      trend = 'VOLATILE';
    } else if (isHL && isLH) {
      pattern = 'Kontraksi harga — Potensi breakout segera';
      confidence = 55;
      trend = 'SIDEWAYS';
    } else if (isHH && !isHL && livePrice < prevSL.price) {
      pattern = 'CHoCH Bearish — Tren berubah! Smart Money mulai jual!';
      confidence = 85;
      smcSignal = 'SELL';
      trend = 'CHoCH_BEAR';
    } else if (isLL && !isLH && livePrice > prevSH.price) {
      pattern = 'CHoCH Bullish — Tren berubah! Smart Money mulai beli!';
      confidence = 85;
      smcSignal = 'BUY';
      trend = 'CHoCH_BULL';
    } else {
      pattern = 'Struktur pasar belum jelas — Menunggu konfirmasi swing berikutnya';
      confidence = 45;
    }
  } else {
    pattern = `Menganalisis swing point (${candles.length} candle terkumpul)...`;
    confidence = 30;
  }

  return {
    asset,
    trend,
    pattern,
    confidence,
    signal: smcSignal,
    orderBlock: orderBlockZone
  };
}

/**
 * Menghitung level Pivot Point standar, Resistance (R1, R2), dan Support (S1, S2).
 * CATATAN BASELINE: Sebelum perbaikan BUG-11, fungsi ini belum memvalidasi high >= low.
 */
export function calculatePivotPoints(high, low, close) {
  const h = Number(high);
  const l = Number(low);
  const c = Number(close);

  if (!Number.isFinite(h) || !Number.isFinite(l) || !Number.isFinite(c) || h <= 0 || l <= 0 || c <= 0) {
    return { valid: false, error: 'Parameter high, low, dan close harus bernilai numerik positif.' };
  }

  if (l > h) {
    return { valid: false, error: 'Parameter Low tidak boleh lebih besar daripada High.' };
  }

  const pivot = (h + l + c) / 3;
  const r1 = (2 * pivot) - l;
  const r2 = pivot + (h - l);
  const s1 = (2 * pivot) - h;
  const s2 = pivot - (h - l);

  let bias = 'NETRAL';
  if (c > r1) bias = 'BULLISH_KUAT';
  else if (c > pivot) bias = 'BULLISH';
  else if (c < s1) bias = 'BEARISH_KUAT';
  else if (c < pivot) bias = 'BEARISH';

  return {
    valid: true,
    pivot: Number(pivot.toFixed(2)),
    r1: Number(r1.toFixed(2)),
    r2: Number(r2.toFixed(2)),
    s1: Number(s1.toFixed(2)),
    s2: Number(s2.toFixed(2)),
    bias
  };
}

/**
 * Mengevaluasi timer cooldown sinyal (dalam detik).
 * CATATAN BASELINE BUG-02: Mengalikan cooldown dengan 2 alih-alih interval polling aktual (5 detik).
 */
export function getCooldownRemainingSeconds(cooldownTicks) {
  const ticks = Number(cooldownTicks) || 0;
  if (ticks <= 0) return 0;
  return ticks * 5;
}
