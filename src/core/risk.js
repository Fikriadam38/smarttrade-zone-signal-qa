/**
 * Core Risk & Money Management Calculator (SmartTrade Zone Signal).
 * Versi Baseline (Pre-Fix): Mereplikasi logika awal app.js untuk verifikasi defect BUG-04.
 */

export function calculateRiskParams({ balance, riskPct, slPips, instrument = 'xau' } = {}) {
  const bal = Number(balance);
  const risk = Number(riskPct);
  const sl = Number(slPips);

  if (!Number.isFinite(bal) || !Number.isFinite(risk) || !Number.isFinite(sl) || bal <= 0 || risk <= 0 || sl <= 0) {
    return {
      valid: false,
      error: 'Semua field harus diisi dengan angka lebih dari 0!'
    };
  }

  if (risk > 100) {
    return {
      valid: false,
      error: 'Persentase risiko tidak boleh melebihi 100%!'
    };
  }

  const riskAmount = bal * (risk / 100);
  let pipValue = 0.10;
  if (instrument === 'btc') {
    pipValue = 0.01;
  } else if (instrument === 'forex') {
    pipValue = 0.10;
  }

  const rawLot = riskAmount / (sl * (pipValue * 100));
  const clamped = rawLot < 0.01;
  const lotSize = (clamped ? 0.01 : rawLot).toFixed(2);
  const profitPotential = (riskAmount * 2).toFixed(2);

  return {
    valid: true,
    instrument,
    riskAmount: Number(riskAmount.toFixed(2)),
    lotSize,
    potentialProfitTP1: Number(riskAmount.toFixed(2)),
    potentialProfitTP2: Number(profitPotential),
    warning: clamped
      ? 'Lot teoretis di bawah minimum broker (0.01); disesuaikan ke 0.01 lot minimum.'
      : null
  };
}
