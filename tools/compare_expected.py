#!/usr/bin/env python3
"""Compare the result files of a run with our values, and print PASS, FAIL or NOT RUN for each check.

  python3 tools/compare_expected.py               # the results in out/ (searched by the paths in data/expected.json)
  python3 tools/compare_expected.py out/ --all    # also fail when a check did not run (after a run of every step)

Our values and their tolerances are in data/expected.json. Each check names a result file (a path inside the output
folder; * matches any folder name), a key in that JSON file (keys joined by dots), and a test:
  eq     the same value                      ge, le   at least, at most
  range  between two values (both included)  approx   our value, plus or minus a tolerance
A check is NOT RUN when its result file is not there (the step did not run), or when the value is one that the
check names as "nothing to compare" (for example NOT COMPARED from tools/find_match.py, which has its own values only
for some settings); that is not a failure. A tolerance
allows for other library versions and other processors, which can change the last digits; a different place or a
different verdict is a real difference.

The output is a Markdown table (the GitHub workflow shows it on the run's summary page) and a count line. Exit
status 1 if a check fails, if no check ran, or (with --all) if a check did not run.
"""
import argparse
import glob
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def get_key(obj, key):
    """obj['a']['b'][0] for key 'a.b.0'. Raises KeyError when a part is missing."""
    cur = obj
    for part in key.split('.'):
        if isinstance(cur, list):
            try:
                cur = cur[int(part)]
            except (ValueError, IndexError):
                raise KeyError(key)
        elif isinstance(cur, dict) and part in cur:
            cur = cur[part]
        else:
            raise KeyError(key)
    return cur


def num(v):
    return isinstance(v, (int, float)) and not isinstance(v, bool)


def fmt(v):
    if isinstance(v, float):
        return '%.4g' % v
    if isinstance(v, list):
        return '[' + ', '.join(fmt(x) for x in v) + ']'
    return str(v)


def tolerance(chk):
    return chk['tol'] if chk.get('tol') is not None else abs(chk['value']) * chk['tol_rel']


def accepted(chk):
    """The accepted values of a check, as text."""
    op, want = chk['op'], chk.get('value')
    if op == 'eq':
        return fmt(want)
    if op == 'ge':
        return 'at least %s' % fmt(want)
    if op == 'le':
        return 'at most %s' % fmt(want)
    if op == 'range':
        return '%s to %s' % (fmt(want[0]), fmt(want[1]))
    if op == 'approx':
        return '%s +- %s' % (fmt(want), fmt(tolerance(chk)))
    raise ValueError('unknown test %r in check %s' % (op, chk.get('id')))


def test(chk, got):
    """True when the value passes the check."""
    op, want = chk['op'], chk.get('value')
    if op == 'eq':
        return got == want
    if not num(got):
        return False
    if op == 'ge':
        return got >= want
    if op == 'le':
        return got <= want
    if op == 'range':
        return want[0] <= got <= want[1]
    if op == 'approx':
        return abs(got - want) <= tolerance(chk)
    raise ValueError('unknown test %r in check %s' % (op, chk.get('id')))


def main():
    ap = argparse.ArgumentParser(description='Compare the result files of a run with our values (data/expected.json).',
                                 formatter_class=argparse.ArgumentDefaultsHelpFormatter)
    ap.add_argument('out', nargs='?', default=str(ROOT / 'out'), help='the output folder of the run')
    ap.add_argument('--expected', default=str(ROOT / 'data' / 'expected.json'), help='our values and tolerances')
    ap.add_argument('--all', action='store_true', help='also fail when a check did not run')
    a = ap.parse_args()
    out = Path(a.out)
    exp = json.load(open(a.expected))
    rows = []
    for chk in exp['checks']:
        files = sorted(glob.glob(str(out / chk['file'])))
        if not files:
            rows.append((chk['id'], chk['title'], chk.get('ours', ''), 'no %s' % chk['file'], 'NOT RUN',
                         accepted(chk)))
            continue
        for f in files:
            label = chk['title']
            if len(files) > 1 or '*' in chk['file']:
                label += ' (%s)' % Path(f).parent.name
            try:
                got = get_key(json.load(open(f)), chk['key'])
            except KeyError:
                rows.append((chk['id'], label, chk.get('ours', ''), 'no value %s' % chk['key'], 'FAIL', accepted(chk)))
                continue
            except (OSError, ValueError) as e:
                rows.append((chk['id'], label, chk.get('ours', ''), 'unreadable: %s' % type(e).__name__, 'FAIL',
                             accepted(chk)))
                continue
            if got in chk.get('not_run_values', []):     # the step itself says that it had nothing to compare
                rows.append((chk['id'], label, chk.get('ours', ''), fmt(got), 'NOT RUN', accepted(chk)))
                continue
            rows.append((chk['id'], label, chk.get('ours', ''), fmt(got), 'PASS' if test(chk, got) else 'FAIL',
                         accepted(chk)))

    print('## Comparison with our values (%s)' % Path(a.expected).name)
    print('')
    print('| check | ours | accepted | yours | result |')
    print('|---|---|---|---|---|')
    for cid, label, ours, got, res, acc in rows:
        print('| %s | %s | %s | %s | **%s** |' % (label, ours, acc, got, res))
    n = {k: sum(1 for r in rows if r[4] == k) for k in ('PASS', 'FAIL', 'NOT RUN')}
    print('')
    print('%d PASS, %d FAIL, %d NOT RUN (%d checks)' % (n['PASS'], n['FAIL'], n['NOT RUN'], len(rows)))
    if n['FAIL']:
        print('FAIL')
        return 1
    if n['PASS'] == 0:
        print('FAIL: no check ran. Run the steps first (bash tools/run.sh).')
        return 1
    if a.all and n['NOT RUN']:
        print('FAIL: %d checks did not run (--all)' % n['NOT RUN'])
        return 1
    print('PASS')
    return 0


if __name__ == '__main__':
    sys.exit(main())
