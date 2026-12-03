"""Menurunkan hasil Run 1 (baseline 1638ec1) dan Run 2 (fa7e01c) untuk 50 test case Black-Box
dari bukti eksekusi nyata (Vitest, Newman, pemeriksaan tambahan, load/security). Tidak ada nilai
yang ditulis tangan: setiap hasil dihitung dari berkas keluaran tool."""
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
R = ROOT / 'reports'
OUT = R / 'evidence' / 'blackbox-evidence.json'

# TC -> daftar bukti. UT:<id> = unit test, N:<no> = request Newman modul 01-03,
# D:<DDT-xx>:<Register|Risk> = iterasi CSV, X:/S: = pemeriksaan tambahan, P:perf = load+security.
MAP = {
    'BB-01': ['UT-AUTH-05', 'N:01.2'], 'BB-02': ['UT-AUTH-01', 'D:DDT-06:Register'],
    'BB-03': ['UT-AUTH-03', 'D:DDT-01:Register'], 'BB-04': ['UT-AUTH-03', 'D:DDT-03:Register'],
    'BB-05': ['UT-AUTH-03', 'D:DDT-02:Register'], 'BB-06': ['UT-AUTH-03', 'D:DDT-04:Register'],
    'BB-07': ['UT-AUTH-02', 'UT-AUTH-04', 'D:DDT-05:Register', 'D:DDT-07:Register'],
    'BB-08': ['UT-AUTH-05', 'N:01.3', 'D:DDT-08:Register'],
    'BB-09': ['UT-AUTH-06', 'N:01.4'], 'BB-10': ['UT-AUTH-07', 'N:01.5'],
    'BB-11': ['S:BUG06'], 'BB-12': ['N:01.6'], 'BB-13': ['UT-AUTH-08', 'N:01.7'],
    'BB-14': ['N:01.8'], 'BB-15': ['N:01.1'], 'BB-16': ['S:BUG09'], 'BB-17': ['S:BUG03'],
    'BB-18': ['UT-SMC-02', 'N:02.4'], 'BB-19': ['UT-SMC-03'], 'BB-20': ['UT-SMC-01'],
    'BB-21': ['UT-SMC-04', 'N:02.3'], 'BB-22': ['UT-SMC-05'], 'BB-23': ['UT-SMC-06'],
    'BB-24': ['UT-SMC-07'], 'BB-25': ['UT-SMC-08'], 'BB-26': ['UT-SMC-08'], 'BB-27': ['UT-SMC-08'],
    'BB-28': ['S:STATE'], 'BB-29': ['UT-SMC-11', 'S:BUG02a'], 'BB-30': ['S:BUG02b'],
    'BB-31': ['UT-NEWS-05', 'N:02.1'], 'BB-32': ['X:BB32'], 'BB-33': ['N:02.2'],
    'BB-34': ['N:03.3'], 'BB-35': ['N:03.4'], 'BB-36': ['S:BUG08'], 'BB-37': ['S:BUG07'],
    'BB-38': ['UT-SMC-09', 'N:02.7'], 'BB-39': ['X:BB39'], 'BB-40': ['UT-SMC-10', 'N:02.8'],
    'BB-41': ['X:BB41'], 'BB-42': ['UT-RISK-01', 'N:02.5'], 'BB-43': ['UT-RISK-05'],
    'BB-44': ['UT-RISK-02', 'D:DDT-06:Risk', 'D:DDT-07:Risk', 'D:DDT-08:Risk'],
    'BB-45': ['UT-RISK-03', 'N:02.6', 'D:DDT-05:Risk', 'S:BUG04ui'],
    'BB-46': ['UT-RISK-04', 'D:DDT-04:Risk', 'S:BUG04ui'],
    'BB-47': ['UT-NEWS-02', 'UT-NEWS-03', 'N:03.1'], 'BB-48': ['S:BUG12'], 'BB-49': ['N:03.2'],
    'BB-50': ['N:03.5', 'P:perf'],
}


def load(p):
    return json.loads(Path(p).read_text(encoding='utf-8'))


def vitest_run2():
    j = load(R / 'unit' / 'vitest-results.json')
    out = {}
    for tr in j['testResults']:
        for ar in tr['assertionResults']:
            m = re.search(r'UT-[A-Z]+-\d+', ar['title'])
            if m:
                out[m.group(0)] = ar['status'] == 'passed'
    return out


def read_text_any(path):
    raw = Path(path).read_bytes()
    if raw[:2] in (b'\xff\xfe', b'\xfe\xff'):
        return raw.decode('utf-16')
    return raw.decode('utf-8', errors='ignore')


def vitest_run1():
    txt = read_text_any(R / 'ci-run1-failed' / 'vitest-run1-failed.log')
    flat = re.sub(r'\x1b\[[0-9;]*m', '', txt).replace('\r', '').replace('\n', '')
    failed = set(re.findall(r'×[^×✓]*?(UT-[A-Z]+-\d+)', flat))
    passed = set(re.findall(r'✓[^×✓]*?(UT-[A-Z]+-\d+)', flat))
    out = {u: False for u in failed}
    out.update({u: True for u in passed if u not in failed})
    return out


def newman_requests(path):
    j = load(path)
    res = {}
    for ex in j['run']['executions']:
        m = re.match(r'(\d\d\.\d)', ex['item']['name'])
        if not m:
            continue
        ok = not any(a.get('error') for a in ex.get('assertions', []))
        res[m.group(1)] = res.get(m.group(1), True) and ok
    return res


def newman_ddt(path):
    j = load(path)
    res = {}
    for ex in j['run']['executions']:
        for a in ex.get('assertions', []):
            m = re.match(r'\[(DDT-\d+)-[^\]]*\]\s*(.*)', a['assertion'])
            if not m:
                continue
            kind = 'Register' if 'Register' in m.group(2) else ('Risk' if 'Risk' in m.group(2) or 'Lot' in m.group(2) else None)
            if kind:
                key = f'{m.group(1)}:{kind}'
                res[key] = res.get(key, True) and not a.get('error')
    return res


def evaluate(token, ctx):
    if token.startswith('UT-'):
        return ctx['ut'].get(token)
    if token.startswith('N:'):
        return ctx['n'].get(token[2:])
    if token.startswith('D:'):
        return ctx['d'].get(token[2:])
    if token.startswith(('X:', 'S:')):
        r = ctx['extra'].get(token)
        return None if r is None else r['passed']
    if token == 'P:perf':
        return ctx.get('perf')
    return None


def main():
    perf = load(R / 'perf' / 'perf-security-summary.json')
    perf_ok = (perf['performance']['totalFailures'] == 0 and perf['securityBaseline']['failedChecks'] == 0
               and perf['performance']['overall']['p95Ms'] < 200)
    ctx1 = {
        'ut': vitest_run1(),
        'n': newman_requests(R / 'ci-run1-failed' / 'newman-summary-run1-failed.json'),
        'd': newman_ddt(R / 'ci-run1-failed' / 'newman-datadriven-summary-run1-failed.json'),
        'extra': load(R / 'evidence' / 'extra-run1-baseline.json')['results'],
        'perf': None,  # skrip load/security baru dibuat setelah perbaikan -> tidak ada Run 1
    }
    ctx2 = {
        'ut': vitest_run2(),
        'n': newman_requests(R / 'api' / 'newman-summary.json'),
        'd': newman_ddt(R / 'api' / 'newman-datadriven-summary.json'),
        'extra': load(R / 'evidence' / 'extra-run2-fixed.json')['results'],
        'perf': perf_ok,
    }
    out, problems = {}, []
    for tc, tokens in MAP.items():
        row = {'tokens': tokens}
        for run, ctx in (('run1', ctx1), ('run2', ctx2)):
            vals = []
            for t in tokens:
                v = evaluate(t, ctx)
                if v is None and t != 'P:perf':
                    problems.append(f'{run} {tc} token {t} tidak ditemukan')
                vals.append(v)
            known = [v for v in vals if v is not None]
            row[run] = 'N/A' if not known else ('PASS' if all(known) else 'FAIL')
        kinds = []
        if any(t.startswith(('UT-', 'N:', 'D:')) for t in tokens):
            kinds.append('Otomatis (Vitest/Newman)')
        if any(t.startswith('X:') for t in tokens):
            kinds.append('Eksekusi langsung fungsi/handler')
        if any(t.startswith('S:') for t in tokens):
            kinds.append('Inspeksi statis otomatis')
        if 'P:perf' in tokens:
            kinds.append('Load & security baseline')
        row['basis'] = ' + '.join(kinds)
        out[tc] = row
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps({'cases': out, 'problems': problems}, indent=2, ensure_ascii=False), encoding='utf-8')
    r1f = [k for k, v in out.items() if v['run1'] == 'FAIL']
    print('problems:', problems)
    print('Run1 FAIL', len(r1f), r1f)
    print('Run1 PASS', sum(1 for v in out.values() if v['run1'] == 'PASS'), 'N/A', sum(1 for v in out.values() if v['run1'] == 'N/A'))
    print('Run2 PASS', sum(1 for v in out.values() if v['run2'] == 'PASS'), 'FAIL', [k for k, v in out.items() if v['run2'] == 'FAIL'])


if __name__ == '__main__':
    main()
