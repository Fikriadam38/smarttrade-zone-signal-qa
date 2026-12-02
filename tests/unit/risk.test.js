import { describe, it, expect } from 'vitest';
import { calculateRiskParams } from '../../src/core/risk.js';

describe('Modul 3a: Risk & Money Management Calculator Unit Tests', () => {
  it('UT-RISK-01: Menghitung lot size standar XAUUSD secara akurat', () => {
    const res = calculateRiskParams({ balance: 1000, riskPct: 2, slPips: 100, instrument: 'xau' });
    expect(res.valid).toBe(true);
    expect(res.riskAmount).toBe(20);
    expect(res.lotSize).toBe('0.02');
    expect(res.potentialProfitTP2).toBe(40);
  });

  it('UT-RISK-02: Menolak input balance, riskPct, atau slPips <= 0 / NaN (EP Invalid)', () => {
    expect(calculateRiskParams({ balance: 0, riskPct: 2, slPips: 100 }).valid).toBe(false);
    expect(calculateRiskParams({ balance: -500, riskPct: 2, slPips: 100 }).valid).toBe(false);
    expect(calculateRiskParams({ balance: 1000, riskPct: 0, slPips: 100 }).valid).toBe(false);
    expect(calculateRiskParams({ balance: 1000, riskPct: 2, slPips: -10 }).valid).toBe(false);
    expect(calculateRiskParams({ balance: 'abc', riskPct: 2, slPips: 100 }).valid).toBe(false);
  });

  it('UT-RISK-03 [BUG-04a]: Menolak persentase risiko di atas 100% (BVA max+1)', () => {
    const overRisk = calculateRiskParams({ balance: 1000, riskPct: 150, slPips: 100, instrument: 'xau' });
    expect(overRisk.valid).toBe(false);
  });

  it('UT-RISK-04 [BUG-04b]: Akun saldo kecil ($10, risk 1%, SL 100) harus clamp ke minimum lot broker 0.01 beserta warning', () => {
    const micro = calculateRiskParams({ balance: 10, riskPct: 1, slPips: 100, instrument: 'xau' });
    expect(micro.valid).toBe(true);
    expect(Number(micro.lotSize)).toBeGreaterThanOrEqual(0.01);
    expect(micro.warning).toBeTruthy();
  });

  it('UT-RISK-05: Mendukung instrumen BTC dan Forex dengan perhitungan valid', () => {
    const btc = calculateRiskParams({ balance: 1000, riskPct: 2, slPips: 200, instrument: 'btc' });
    const fx = calculateRiskParams({ balance: 1000, riskPct: 1, slPips: 50, instrument: 'forex' });
    expect(btc.valid).toBe(true);
    expect(fx.valid).toBe(true);
    expect(fx.lotSize).toBe('0.02');
  });
});
