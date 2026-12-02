import crypto from 'node:crypto';

const DEFAULT_SECRET = process.env.JWT_SECRET || 'smarttrade-staging-hmac-key-2026';

// Akun dummy khusus lingkungan staging/pengujian (tanpa kredensial produksi asli)
const TEST_USERS = [
  {
    id: 1001,
    fullName: 'Fikri Adam',
    email: 'fikri.tester@smarttrade.local',
    passwordHash: hashPassword('Tester1234'),
    role: 'vip_trader',
    tier: 'VIP'
  },
  {
    id: 1002,
    fullName: 'QA Automation User',
    email: 'qa.automation@smarttrade.local',
    passwordHash: hashPassword('QaPass2026'),
    role: 'tester',
    tier: 'STANDARD'
  },
  {
    id: 1000,
    fullName: 'Admin Staging',
    email: 'admin@smarttrade.local',
    passwordHash: hashPassword('AdminStage1'),
    role: 'admin',
    tier: 'ADMIN'
  }
];

const registeredUsers = new Map(TEST_USERS.map((u) => [u.email.toLowerCase(), u]));

/**
 * Menghasilkan hash SHA-256 deterministik untuk kata sandi akun uji.
 */
export function hashPassword(password) {
  return crypto.createHash('sha256').update(String(password)).digest('hex');
}

/**
 * Memvalidasi input pendaftaran akun menggunakan aturan EP & BVA.
 * Aturan: nama 3-80 karakter, format email valid, kata sandi 8-20 karakter
 * dengan kombinasi huruf dan angka.
 */
export function validateRegistrationInput({ fullName, email, password } = {}) {
  if (!fullName || typeof fullName !== 'string' || fullName.trim().length < 3 || fullName.trim().length > 80) {
    return { valid: false, code: 400, error: 'Nama lengkap wajib diisi (3-80 karakter).' };
  }

  if (!email || typeof email !== 'string') {
    return { valid: false, code: 400, error: 'Alamat email wajib diisi.' };
  }

  const normalizedEmail = email.trim().toLowerCase();
  const emailRegex = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
  if (!emailRegex.test(normalizedEmail) || normalizedEmail.length > 120) {
    return { valid: false, code: 400, error: 'Format email tidak valid.' };
  }

  if (typeof password !== 'string' || password.length < 8 || password.length > 20) {
    return { valid: false, code: 400, error: 'Kata sandi harus terdiri dari 8 sampai 20 karakter.' };
  }

  if (!/[A-Za-z]/.test(password) || !/[0-9]/.test(password)) {
    return { valid: false, code: 400, error: 'Kata sandi wajib mengandung kombinasi huruf dan angka.' };
  }

  return {
    valid: true,
    normalized: {
      fullName: fullName.trim(),
      email: normalizedEmail,
      password
    }
  };
}

/**
 * Mendaftarkan akun baru pada store staging in-memory.
 */
export function registerTestUser(payload) {
  const check = validateRegistrationInput(payload);
  if (!check.valid) {
    return { ok: false, status: check.code, error: check.error };
  }

  const { fullName, email, password } = check.normalized;
  if (registeredUsers.has(email)) {
    return { ok: false, status: 409, error: 'Email sudah terdaftar di sistem.' };
  }

  const newUser = {
    id: 1000 + registeredUsers.size + 1,
    fullName,
    email,
    passwordHash: hashPassword(password),
    role: 'trader',
    tier: 'STANDARD'
  };
  registeredUsers.set(email, newUser);

  return {
    ok: true,
    status: 201,
    user: { id: newUser.id, fullName: newUser.fullName, email: newUser.email, role: newUser.role, tier: newUser.tier }
  };
}

/**
 * Menghasilkan token JWT HMAC-SHA256 sederhana untuk autentikasi Bearer API.
 */
export function createAuthToken(user, ttlSeconds = 3600) {
  const header = Buffer.from(JSON.stringify({ alg: 'HS256', typ: 'JWT' })).toString('base64url');
  const nowSec = Math.floor(Date.now() / 1000);
  const body = Buffer.from(JSON.stringify({
    sub: user.id,
    email: user.email,
    fullName: user.fullName,
    role: user.role,
    tier: user.tier,
    iat: nowSec,
    exp: nowSec + ttlSeconds
  })).toString('base64url');
  const signature = crypto.createHmac('sha256', DEFAULT_SECRET).update(`${header}.${body}`).digest('base64url');
  return `${header}.${body}.${signature}`;
}

/**
 * Memverifikasi token JWT Bearer dan mengembalikan payload pengguna jika sah.
 */
export function verifyAuthToken(authHeader) {
  if (!authHeader || typeof authHeader !== 'string' || !authHeader.startsWith('Bearer ')) {
    return { valid: false, status: 401, error: 'Token otorisasi Bearer tidak ditemukan.' };
  }

  const token = authHeader.slice(7).trim();
  const parts = token.split('.');
  if (parts.length !== 3) {
    return { valid: false, status: 401, error: 'Struktur token JWT tidak valid.' };
  }

  const [header, body, sig] = parts;
  const expectedSig = crypto.createHmac('sha256', DEFAULT_SECRET).update(`${header}.${body}`).digest('base64url');

  const sigBuf = Buffer.from(sig);
  const expectedBuf = Buffer.from(expectedSig);
  if (sigBuf.length !== expectedBuf.length || !crypto.timingSafeEqual(sigBuf, expectedBuf)) {
    return { valid: false, status: 401, error: 'Signature token tidak sah.' };
  }

  try {
    const payload = JSON.parse(Buffer.from(body, 'base64url').toString('utf8'));
    if (payload.exp && payload.exp < Math.floor(Date.now() / 1000)) {
      return { valid: false, status: 401, error: 'Token sesi telah kedaluwarsa.' };
    }
    return { valid: true, payload };
  } catch {
    return { valid: false, status: 401, error: 'Payload token rusak.' };
  }
}

/**
 * Melakukan autentikasi login dan menerbitkan Bearer token untuk chaining API.
 */
export function authenticateUser({ email, password } = {}) {
  if (!email || typeof email !== 'string' || !password || typeof password !== 'string') {
    return { ok: false, status: 400, error: 'Email dan kata sandi wajib diisi.' };
  }

  const user = registeredUsers.get(email.trim().toLowerCase());
  if (!user || user.passwordHash !== hashPassword(password)) {
    return { ok: false, status: 401, error: 'Email atau kata sandi salah.' };
  }

  const token = createAuthToken(user);
  return {
    ok: true,
    status: 200,
    token,
    user: { id: user.id, fullName: user.fullName, email: user.email, role: user.role, tier: user.tier }
  };
}

/**
 * Mereset pendaftar tambahan agar pengujian unit terisolasi tetap bersih.
 */
export function resetTestUsers() {
  registeredUsers.clear();
  for (const u of TEST_USERS) {
    registeredUsers.set(u.email.toLowerCase(), u);
  }
}
