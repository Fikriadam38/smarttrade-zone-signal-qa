# Deliverable 4 — Repositori Git, Konfigurasi CI/CD & Cara Menjalankan Pengujian

Seluruh source code aplikasi dan otomasi pengujian tersimpan lengkap di direktori proyek ini (`C:\Users\USER\.gemini\antigravity\scratch\SmartTradeZoneSignal`) dengan riwayat Git dua fase otentik:

- **Commit `1638ec1`** — `test: baseline pre-fix state exposing defects BUG-01..BUG-12 with CI workflow`
  - **Run 1 Vitest**: 24 Passed / **5 Failed** (menangkap `BUG-01`, `BUG-02`, `BUG-04`, `BUG-11`)
  - **Run 1 Newman**: 41 Passed / **6 Failed** (Modul 01-03) + 26 Passed / **2 Failed** (Data-Driven CSV)
- **Commit `fa7e01c`** — `fix: resolve BUG-01..BUG-12 verified by Vitest coverage (99.19%) and Newman API (75/75 assertions)`
  - **Run 2 Vitest**: **29/29 Passed (100%)**, Statements **99.19%**, Branches **90.19%**, Functions **100%**
  - **Run 2 Newman**: **47/47 Passed** (Modul 01-03, avg 3ms) + **28/28 Passed** (CSV DDT 8 rows, avg 1ms) = **75/75 Assertions Lulus**
  - **Bonus Performance & Security (`scripts/run-perf-security-ci.js`)**: **1,500 reqs**, **3446.43 req/s**, **0% Error**, **p95 = 9.33 ms**, Security **5/5 PASS**.

## Status GitHub Repository & GitHub Actions Cloud (Terverifikasi Online)
- **Tautan Repositori Publik:** `https://github.com/Fikriadam38/smarttrade-zone-signal-qa` (Branch `main`)
- **Status Workflow CI Cloud:** **Success** (`SmartTrade Zone Signal CI` — `Vitest & V8 Coverage` + `Automated API Newman` + Artifacts)
- **Keterpisahan Mata Kuliah:** Repositori publik ini khusus berisi kode aplikasi SmartTrade Zone Signal dan deliverable **UAS PVAL (`UAS-PDV-Kelompok 3`)** tanpa file tugas mata kuliah lain.
- **Perintah Pembaruan (bila ada update data UAT/SUS):**
  ```bash
  git add .
  git commit -m "docs: update hasil UAT dan SUS lapangan"
  git push
  ```
- *Catatan Keamanan:* `postman/staging.postman_environment.json` dan `src/core/auth.js` hanya memuat kredensial dummy staging (`*.local`), tanpa password maupun API key asli.

## Daftar Berkas Kunci Pengujian di Repositori
- Unit Tests: `tests/unit/*.test.js`
- Core Logic Teruji: `src/core/{auth,smc,risk,news}.js`
- REST API Staging: `api/{health,signal,calendar,proxy,assetlinks}.js`, `api/auth/*.js`, `api/smc/analyze.js`, `api/risk/calculate.js`, `api/market/pivot.js`
- Postman Collection & CSV: `postman/SmartTradeZoneSignal.postman_collection.json`, `postman/staging.postman_environment.json`, `postman/data/ep_bva_dataset.csv`
- CI Workflow: `.github/workflows/ci.yml`
- Performance Script: `tests/perf/k6-load-test.js`, `scripts/run-perf-security-ci.js`
