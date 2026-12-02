import { createRequire } from 'node:module';
import fs from 'node:fs';
import path from 'node:path';
import { createStagingServer } from '../server/staging-server.js';
import { resetTestUsers } from '../src/core/auth.js';

const require = createRequire(import.meta.url);
const newman = require('newman');

const PORT = 3100;
const OUT_DIR = path.resolve('reports/api');
fs.mkdirSync(OUT_DIR, { recursive: true });

function runNewmanAsync(options) {
  return new Promise((resolve, reject) => {
    newman.run(options, (err, summary) => {
      if (err) return reject(err);
      resolve(summary);
    });
  });
}

async function main() {
  process.env.STAGING_OFFLINE_MOCK = '1';
  resetTestUsers();
  const server = createStagingServer();
  await new Promise((resolve) => server.listen(PORT, '127.0.0.1', resolve));
  console.log(`Staging API Server started on http://127.0.0.1:${PORT}`);

  let hasFailures = false;

  try {
    // 1. Jalankan 3 Modul Utama (Auth + SMC/Risk + Calendar/Proxy) dengan Newman + htmlextra
    console.log('\n=== Menjalankan Postman Collection (Modul 01-03) ===');
    const mainSummary = await runNewmanAsync({
      collection: path.resolve('postman/SmartTradeZoneSignal.postman_collection.json'),
      environment: path.resolve('postman/staging.postman_environment.json'),
      folder: [
        '01. Modul Auth & Health',
        '02. Modul Signal, SMC & Risk Analysis',
        '03. Modul Calendar, Proxy & AssetLinks'
      ],
      reporters: ['cli', 'htmlextra', 'json'],
      reporter: {
        htmlextra: {
          export: path.join(OUT_DIR, 'newman-report.html'),
          title: 'SmartTrade Zone Signal - Automated API Test Report',
          browserTitle: 'SmartTrade API Report (Newman)'
        },
        json: {
          export: path.join(OUT_DIR, 'newman-summary.json')
        }
      }
    });

    if (mainSummary.run.failures.length > 0) {
      hasFailures = true;
    }

    // 2. Jalankan Folder Data-Driven EP & BVA dengan Dataset CSV
    resetTestUsers();
    console.log('\n=== Menjalankan Data-Driven CSV Test Suite (Folder 04) ===');
    const ddSummary = await runNewmanAsync({
      collection: path.resolve('postman/SmartTradeZoneSignal.postman_collection.json'),
      environment: path.resolve('postman/staging.postman_environment.json'),
      folder: ['04. Data-Driven EP & BVA Suite'],
      iterationData: path.resolve('postman/data/ep_bva_dataset.csv'),
      reporters: ['cli', 'htmlextra', 'json'],
      reporter: {
        htmlextra: {
          export: path.join(OUT_DIR, 'newman-datadriven-report.html'),
          title: 'SmartTrade Zone Signal - Data-Driven CSV EP/BVA Report'
        },
        json: {
          export: path.join(OUT_DIR, 'newman-datadriven-summary.json')
        }
      }
    });

    if (ddSummary.run.failures.length > 0) {
      hasFailures = true;
    }
  } finally {
    server.close();
  }

  if (hasFailures) {
    console.error('\n[API TEST SUITE] Gagal: Terdeteksi kegagalan assertion pada endpoint/skenario uji.');
    process.exit(1);
  }
  console.log('\n[API TEST SUITE] Sukses: Seluruh endpoint dan skenario data-driven lulus 100%.');
}

main().catch((err) => {
  console.error(err);
  process.exit(1);
});
