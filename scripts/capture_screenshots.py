import os
import subprocess
import time
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / 'UAS-PDV-Kelompok' / '06_Bug_Report_dan_Bukti' / 'screenshots'
OUT.mkdir(parents=True, exist_ok=True)
EDGE = r'C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe'


def wait_http(url, timeout=12):
    deadline = time.time() + timeout
    while time.time() < deadline:
        try:
            with urllib.request.urlopen(url, timeout=2) as r:
                if r.status == 200:
                    return True
        except Exception:
            time.sleep(0.25)
    raise RuntimeError(f'Timeout waiting for {url}')


def snap(url, filename, budget=2500):
    target = OUT / filename
    cmd = [
        EDGE,
        '--headless',
        '--disable-gpu',
        '--no-sandbox',
        '--host-resolver-rules=MAP * ~NOTFOUND, EXCLUDE 127.0.0.1, EXCLUDE localhost',
        f'--virtual-time-budget={budget}',
        '--window-size=1280,900',
        f'--screenshot={target}',
        url,
    ]
    res = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, timeout=30)
    if not target.exists() or target.stat().st_size == 0:
        raise RuntimeError(f'Failed screenshot {filename}: {res.stderr}')
    print(f'Saved: {target} ({target.stat().st_size} bytes)')


def main():
    env = os.environ.copy()
    env['STAGING_OFFLINE_MOCK'] = '1'
    env['PORT'] = '3100'
    srv = subprocess.Popen(
        ['node', 'server/staging-server.js'],
        cwd=str(ROOT),
        env=env,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
    )
    try:
        wait_http('http://127.0.0.1:3100/api/health')
        snap('http://127.0.0.1:3100/?qaView=login', '01_ui_login_bug06_fixed.png', budget=3000)
        snap('http://127.0.0.1:3100/?qaView=signal', '02_ui_signals_bug07_fixed.png', budget=4500)
        snap('http://127.0.0.1:3100/?qaView=analysis', '03_ui_analysis_bug04_bug12_fixed.png', budget=4500)
    finally:
        srv.terminate()
        srv.wait(timeout=5)

    snap((ROOT / 'reports' / 'coverage' / 'index.html').resolve().as_uri(), '04_report_vitest_coverage.png', budget=1500)
    snap((ROOT / 'reports' / 'ci-run1-failed' / 'newman-report-run1-failed.html').resolve().as_uri(), '05_report_newman_run1_failed.png', budget=2000)
    snap((ROOT / 'reports' / 'api' / 'newman-report.html').resolve().as_uri(), '06_report_newman_run2_passed.png', budget=2000)
    snap((ROOT / 'reports' / 'api' / 'newman-datadriven-report.html').resolve().as_uri(), '07_report_newman_ddt_passed.png', budget=2000)


if __name__ == '__main__':
    main()
