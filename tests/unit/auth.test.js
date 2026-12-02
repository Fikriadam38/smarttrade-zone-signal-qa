import { describe, it, expect, beforeEach } from 'vitest';
import {
  validateRegistrationInput,
  registerTestUser,
  authenticateUser,
  createAuthToken,
  verifyAuthToken,
  resetTestUsers
} from '../../src/core/auth.js';

describe('Modul 1: Auth & Session Security Unit Tests', () => {
  beforeEach(() => {
    resetTestUsers();
  });

  it('UT-AUTH-01: Menolak nama kosong atau kurang dari 3 karakter (BVA min-1)', () => {
    const resEmpty = validateRegistrationInput({ fullName: '', email: 'a@b.com', password: 'Password1' });
    const resShort = validateRegistrationInput({ fullName: 'AB', email: 'a@b.com', password: 'Password1' });
    expect(resEmpty.valid).toBe(false);
    expect(resShort.valid).toBe(false);
  });

  it('UT-AUTH-02: Menolak format email tidak valid atau kosong (EP Invalid)', () => {
    expect(validateRegistrationInput({ fullName: 'Fikri Adam', email: '', password: 'Password1' }).valid).toBe(false);
    expect(validateRegistrationInput({ fullName: 'Fikri Adam', email: 'tanpa-at.com', password: 'Password1' }).valid).toBe(false);
  });

  it('UT-AUTH-03: Validasi BVA panjang password 7 (fail), 8 (pass), 20 (pass), 21 (fail)', () => {
    expect(validateRegistrationInput({ fullName: 'Tester User', email: 'u1@test.local', password: 'Abc1234' }).valid).toBe(false);
    expect(validateRegistrationInput({ fullName: 'Tester User', email: 'u1@test.local', password: 'Abc12345' }).valid).toBe(true);
    expect(validateRegistrationInput({ fullName: 'Tester User', email: 'u1@test.local', password: 'Abcdefghij1234567890' }).valid).toBe(true);
    expect(validateRegistrationInput({ fullName: 'Tester User', email: 'u1@test.local', password: 'Abcdefghij12345678901' }).valid).toBe(false);
  });

  it('UT-AUTH-04: Menolak password tanpa kombinasi huruf dan angka', () => {
    expect(validateRegistrationInput({ fullName: 'Tester User', email: 'u2@test.local', password: 'onlyletters' }).valid).toBe(false);
    expect(validateRegistrationInput({ fullName: 'Tester User', email: 'u2@test.local', password: '123456789' }).valid).toBe(false);
  });

  it('UT-AUTH-05: Pendaftaran user baru berhasil (201) dan menolak duplikat email (409)', () => {
    const first = registerTestUser({ fullName: 'Trader Baru', email: 'baru@smarttrade.local', password: 'PassWord12' });
    const dup = registerTestUser({ fullName: 'Trader Duplikat', email: 'BARU@smarttrade.local', password: 'PassWord12' });
    expect(first.ok).toBe(true);
    expect(first.status).toBe(201);
    expect(dup.ok).toBe(false);
    expect(dup.status).toBe(409);
  });

  it('UT-AUTH-06: Login valid mengembalikan JWT Bearer token yang dapat diverifikasi', () => {
    const login = authenticateUser({ email: 'fikri.tester@smarttrade.local', password: 'Tester1234' });
    expect(login.ok).toBe(true);
    expect(login.token).toBeTypeOf('string');
    const verified = verifyAuthToken(`Bearer ${login.token}`);
    expect(verified.valid).toBe(true);
    expect(verified.payload.role).toBe('vip_trader');
  });

  it('UT-AUTH-07: Login gagal pada password salah atau field kosong (401/400)', () => {
    expect(authenticateUser({ email: '', password: '' }).status).toBe(400);
    expect(authenticateUser({ email: 'fikri.tester@smarttrade.local', password: 'WrongPassword' }).status).toBe(401);
  });

  it('UT-AUTH-08: Menolak token rusak, signature palsu, atau token kedaluwarsa', () => {
    expect(verifyAuthToken('').valid).toBe(false);
    expect(verifyAuthToken('Bearer invalid.token').valid).toBe(false);
    const validTok = createAuthToken({ id: 1, email: 'a@b.local', fullName: 'A', role: 'trader', tier: 'STANDARD' }, 60);
    const tampered = `${validTok.slice(0, -4)}XXXX`;
    expect(verifyAuthToken(`Bearer ${tampered}`).valid).toBe(false);

    const expired = createAuthToken({ id: 1, email: 'a@b.local', fullName: 'A', role: 'trader', tier: 'STANDARD' }, -10);
    expect(verifyAuthToken(`Bearer ${expired}`).valid).toBe(false);
  });
});
