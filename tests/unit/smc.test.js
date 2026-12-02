import { describe, it, expect } from 'vitest';
import {
  findSwingPoints,
  analyzeSMC,
  calculatePivotPoints,
  getCooldownRemainingSeconds
} from '../../src/core/smc.js';

const makeCandle = (open, high, low, close, time = '10:00') => ({ open, high, low, close, time });

describe('Modul 2: Smart Money Concepts (SMC) & Pivot Point Unit Tests', () => {
  it('UT-SMC-01: findSwingPoints mengembalikan larik kosong jika jumlah candle < 3', () => {
    expect(findSwingPoints([]).swingHighs).toEqual([]);
    expect(findSwingPoints([makeCandle(10, 12, 9, 11)]).swingLows).toEqual([]);
  });

  it('UT-SMC-02: analyzeSMC mengembalikan ANALYZING jika candle < 5', () => {
    const res = analyzeSMC('xau', 3560, [makeCandle(1, 2, 1, 2), makeCandle(2, 3, 1, 2)]);
    expect(res.trend).toBe('ANALYZING');
    expect(res.confidence).toBe(0);
    expect(res.signal).toBeNull();
  });

  it('UT-SMC-03: analyzeSMC mendeteksi struktur belum cukup swing (< 2 swing points)', () => {
    const flatCandles = [
      makeCandle(100, 101, 99, 100),
      makeCandle(101, 102, 100, 101),
      makeCandle(102, 103, 101, 102),
      makeCandle(103, 104, 102, 103),
      makeCandle(104, 105, 103, 104)
    ];
    const res = analyzeSMC('xau', 105, flatCandles);
    expect(res.confidence).toBe(30);
    expect(res.trend).toBe('SIDEWAYS');
  });

  it('UT-SMC-04: analyzeSMC mendeteksi BOS Bullish (HH+HL) beserta Order Block bearish', () => {
    const bullishBosCandles = [
      makeCandle(100, 102, 98, 101),
      makeCandle(101, 110, 99, 105),  // SH1 = 110
      makeCandle(105, 105, 90, 92),   // SL1 = 90 (bearish close < open)
      makeCandle(92, 108, 96, 107),
      makeCandle(107, 120, 102, 115), // SH2 = 120 (HH)
      makeCandle(115, 112, 100, 110), // SL2 = 100 (HL)
      makeCandle(110, 116, 105, 115)
    ];
    const res = analyzeSMC('xau', 125, bullishBosCandles);
    expect(res.trend).toBe('BULLISH');
    expect(res.signal).toBe('BUY');
    expect(res.confidence).toBe(90);
    expect(res.orderBlock).not.toBeNull();
  });

  it('UT-SMC-05: analyzeSMC mendeteksi Struktur Bullish menunggu BOS bila livePrice <= lastSH', () => {
    const bullishCandles = [
      makeCandle(100, 102, 98, 101),
      makeCandle(101, 110, 99, 105),
      makeCandle(105, 105, 90, 92),
      makeCandle(92, 108, 96, 107),
      makeCandle(107, 120, 102, 115),
      makeCandle(115, 112, 100, 110),
      makeCandle(110, 116, 105, 115)
    ];
    const res = analyzeSMC('xau', 115, bullishCandles);
    expect(res.trend).toBe('BULLISH');
    expect(res.confidence).toBe(70);
    expect(res.signal).toBe('BUY');
  });

  it('UT-SMC-06: analyzeSMC mendeteksi BOS Bearish (LL+LH) beserta Order Block bullish', () => {
    const exactBearish = [
      makeCandle(130, 130, 125, 129),
      makeCandle(129, 140, 126, 135), // SH1 = 140
      makeCandle(135, 132, 115, 120), // SL1 = 115
      makeCandle(120, 128, 118, 127), // bullish close > open
      makeCandle(127, 133, 117, 125), // SH2 = 133 (LH)
      makeCandle(125, 120, 105, 110), // SL2 = 105 (LL)
      makeCandle(110, 118, 108, 112)
    ];
    const res = analyzeSMC('xau', 100, exactBearish);
    expect(res.trend).toBe('BEARISH');
    expect(res.signal).toBe('SELL');
    expect(res.confidence).toBe(90);
    expect(res.orderBlock).not.toBeNull();
  });

  it('UT-SMC-07: analyzeSMC mendeteksi Struktur Bearish menunggu BOS bila livePrice >= lastSL', () => {
    const bearishCandles = [
      makeCandle(130, 130, 125, 129),
      makeCandle(129, 140, 126, 135),
      makeCandle(135, 132, 115, 120),
      makeCandle(120, 128, 118, 127),
      makeCandle(127, 133, 117, 125),
      makeCandle(125, 120, 105, 110),
      makeCandle(110, 118, 108, 112)
    ];
    const res = analyzeSMC('xau', 112, bearishCandles);
    expect(res.trend).toBe('BEARISH');
    expect(res.confidence).toBe(70);
    expect(res.signal).toBe('SELL');
  });

  it('UT-SMC-08: analyzeSMC mendeteksi VOLATILE (HH+LL), SIDEWAYS (HL+LH), dan CHoCH Bearish/Bullish', () => {
    const volatileCandles = [
      makeCandle(100, 105, 98, 101),
      makeCandle(101, 115, 99, 112),
      makeCandle(112, 113, 95, 97),
      makeCandle(97, 125, 96, 120),
      makeCandle(120, 121, 90, 92),
      makeCandle(92, 100, 91, 98)
    ];
    expect(analyzeSMC('btc', 100, volatileCandles).trend).toBe('VOLATILE');

    const sidewaysCandles = [
      makeCandle(100, 105, 98, 101),
      makeCandle(101, 125, 99, 112), // SH1 = 125
      makeCandle(112, 113, 90, 95),  // SL1 = 90
      makeCandle(95, 120, 96, 115),  // SH2 = 120 (LH)
      makeCandle(115, 116, 94, 98),  // SL2 = 94 (HL)
      makeCandle(98, 105, 96, 102)
    ];
    expect(analyzeSMC('xau', 102, sidewaysCandles).trend).toBe('SIDEWAYS');

    const chochBear = [
      makeCandle(100, 105, 98, 101),
      makeCandle(101, 115, 99, 112),
      makeCandle(112, 113, 95, 97), // prevSL = 95
      makeCandle(97, 125, 96, 120), // SH2 = 125 (HH)
      makeCandle(120, 121, 95, 98), // lastSL = 95 (not HL)
      makeCandle(98, 105, 97, 100)
    ];
    expect(analyzeSMC('xau', 90, chochBear).trend).toBe('CHoCH_BEAR');

    const chochBull = [
      makeCandle(130, 130, 125, 129),
      makeCandle(129, 140, 126, 135), // prevSH = 140
      makeCandle(135, 132, 115, 120),
      makeCandle(120, 140, 118, 130), // SH2 = 140 (not LH)
      makeCandle(130, 132, 105, 110), // SL2 = 105 (LL)
      makeCandle(110, 118, 108, 115)
    ];
    expect(analyzeSMC('xau', 145, chochBull).trend).toBe('CHoCH_BULL');

    const unclearCandles = [...chochBear];
    const unclearRes = analyzeSMC('xau', 110, unclearCandles); // livePrice >= prevSL -> fallback else
    expect(unclearRes.trend).toBe('SIDEWAYS');
    expect(unclearRes.confidence).toBe(45);
  });

  it('UT-SMC-09: calculatePivotPoints menghitung Pivot, R1/R2, S1/S2 dan bias pasar akurat', () => {
    const res = calculatePivotPoints(3600, 3540, 3580);
    expect(res.valid).toBe(true);
    expect(res.pivot).toBe(3573.33);
    expect(res.r1).toBe(3606.67);
    expect(res.s1).toBe(3546.67);
    expect(res.bias).toBe('BULLISH');

    expect(calculatePivotPoints(3560, 3540, 3590).bias).toBe('BULLISH_KUAT');
    expect(calculatePivotPoints(3600, 3540, 3560).bias).toBe('BEARISH');
    expect(calculatePivotPoints(3600, 3580, 3550).bias).toBe('BEARISH_KUAT');
    expect(calculatePivotPoints(3600, 3500, 3550).bias).toBe('NETRAL');
  });

  it('UT-SMC-10 [BUG-11]: calculatePivotPoints wajib menolak input tidak logis (low > high)', () => {
    expect(calculatePivotPoints(3500, 3600, 3550).valid).toBe(false);
    expect(calculatePivotPoints('abc', 3500, 3550).valid).toBe(false);
  });

  it('UT-SMC-11 [BUG-02]: getCooldownRemainingSeconds harus selaras dengan polling 5 detik/tick', () => {
    expect(getCooldownRemainingSeconds(10)).toBe(50);
    expect(getCooldownRemainingSeconds(0)).toBe(0);
  });
});
