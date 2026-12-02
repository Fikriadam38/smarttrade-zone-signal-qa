import { describe, it, expect } from 'vitest';
import {
  getNewsVerdict,
  evaluateNewsRelease,
  buildLiveSignalPayload
} from '../../src/core/news.js';

describe('Modul 3b: Economic News & MT5 Signal Generator Unit Tests', () => {
  it('UT-NEWS-01: getNewsVerdict mengklasifikasikan semua kategori probabilitas dengan benar (BVA)', () => {
    expect(getNewsVerdict(70).text).toBe('STRONG SELL');
    expect(getNewsVerdict(69).text).toBe('SELL (bias)');
    expect(getNewsVerdict(55).text).toBe('SELL (bias)');
    expect(getNewsVerdict(50).text).toBe('NETRAL / WAIT');
    expect(getNewsVerdict(46).text).toBe('NETRAL / WAIT');
    expect(getNewsVerdict(45).text).toBe('BUY (bias)');
    expect(getNewsVerdict(34).text).toBe('STRONG BUY');
    expect(getNewsVerdict(NaN).text).toBe('TIDAK VALID');
  });

  it('UT-NEWS-02: evaluateNewsRelease mengonfirmasi Prelim GDP 4.3% > 3.5% -> SELL Emas', () => {
    const gdp = evaluateNewsRelease({ actual: '4.3%', forecast: '3.5%' });
    expect(gdp.valid).toBe(true);
    expect(gdp.direction).toBe('SELL');
    expect(gdp.baseSell).toBe(78);
  });

  it('UT-NEWS-03: evaluateNewsRelease mengonfirmasi PPI 0.3% < 0.4% -> BUY & PCE 0.3% = 0.3% -> WAIT', () => {
    const ppi = evaluateNewsRelease({ actual: '0.3%', forecast: '0.4%' });
    expect(ppi.direction).toBe('BUY');

    const pce = evaluateNewsRelease({ actual: '0.3%', forecast: '0.3%' });
    expect(pce.direction).toBe('WAIT');
  });

  it('UT-NEWS-04: Menangani nilai berita kosong atau tidak valid secara aman', () => {
    const bad = evaluateNewsRelease({ actual: '', forecast: '3.5%' });
    expect(bad.valid).toBe(false);
    expect(bad.direction).toBe('WAIT');
  });

  it('UT-NEWS-05 [BUG-01]: buildLiveSignalPayload XAUUSD harus mencerminkan kisaran harga live pasar emas 2026 (> $3,000), bukan harga kadaluarsa $2,658', () => {
    const sig = buildLiveSignalPayload('XAUUSD');
    expect(sig.symbol).toBe('XAUUSD');
    expect(sig.entry_price).toBeGreaterThan(3000);
  });
});
