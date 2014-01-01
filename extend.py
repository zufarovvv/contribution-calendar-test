"""Generate explicitly synthetic calendar fixtures for a disposable clone of the test repository.

The default (or --dry-run) prints a plan. --pilot and --build only work on
an untouched bare clone of the original 2026 sample and never push.
"""
from collections import Counter
from datetime import date, datetime, timedelta, timezone
from pathlib import Path
import argparse, calendar, random, subprocess, tempfile

BASE = '33fe7935519592f842e15d8cf8a2cc254509890c'
LOGIN = 'zufarovvv'
TEMPLATE = '''# Synthetic GitHub Contribution Calendar test

The entire history of this repository is synthetic. Simulated author and
committer timestamps cover 2014-01-01 through 2026-12-29 UTC, including
dates before account registration. These records are test data only.
They do not document development, employment or account age.

The baseline is 1,782 synthetic samples in 2026. The extension adds fixtures
for 2014–2025 and 1,515 further samples in 2026. GitHub independently assigns
calendar shades and may combine these with unrelated activity.

## Reproducing the test

Run `python3 extend.py --dry-run` from a full checkout to see the plan.
The original `generate.py` is only for the 2026 baseline.
For local tests use an isolated bare clone at the exact baseline revision
listed in extend.py. Run `python3 /path/to/extend.py --pilot` there for
five samples or `--build` on a fresh baseline clone for the entire plan.
Neither command uploads anything. Trying again on a populated branch stops.
'''

def git(*cmd):
    return subprocess.check_output(['git', *cmd], text=True).strip()

def plan():
    before = Counter(date.fromisoformat(d) for d in git('log','--format=%as',BASE).splitlines())
    if sum(before.values()) != 1782 or len(before)!=318:
        raise SystemExit('Wrong baseline')
    additions = Counter()
    for year in range(2014,2026):
        rng = random.Random(2014000 + year)
        jan = date(year,1,1)
        n = 365 + int(calendar.isleap(year))
        # Include both endpoints and sample the rest without replacement.
        selected = [0,n-1] + rng.sample(range(1,n-1),round(n*rng.uniform(.86,.895))-2)
        rng.shuffle(selected)
        for i, offset in enumerate(selected):
            additions[jan+timedelta(days=offset)] = 6 if i < round(.85*len(selected)) else rng.randint(1,5)
    # Raise low counts first, with a small bias toward January–June.
    rng = random.Random(2026)
    bonus = {d:rng.uniform(-1.4,1.4) + (1 if d.month<=6 else 0) for d in sorted(before)}
    for _ in range(round(sum(before.values())*.85)):
        d = min(bonus, key=lambda day: before[day]+additions[day]-bonus[day])
        additions[d] += 1
    return before, +additions

def stamps(additions):
    for d,n in sorted(additions.items()):
        start = datetime(d.year,d.month,d.day,10,tzinfo=timezone.utc)
        for j in range(n):
            yield start+timedelta(minutes=4*j)

def build(times):
    if (git('rev-parse','--is-bare-repository')!='true' or git('rev-parse','refs/heads/main')!=BASE
        or git('symbolic-ref','HEAD')!='refs/heads/main'):
        raise SystemExit('Expected a fresh bare clone of the baseline on main')
    if times[-1]>datetime.now(timezone.utc):
        raise SystemExit('Future timestamps blocked')
    if git('log','-1','--format=%an',BASE)!=LOGIN:
        raise SystemExit('Unexpected baseline author')
    email=git('log','-1','--format=%ae',BASE)
    with tempfile.TemporaryFile() as f:
        def put(s):
            f.write((s+'\n').encode())
        def data(content):
            put('data '+str(len(content)))
            f.write(content+b'\n')
        for i,t in enumerate(times,1):
            put('commit refs/heads/main')
            for role in ('author','committer'):
                put(f'{role} {LOGIN} <{email}> {int(t.timestamp())} +0000')
            data(f'[synthetic] Calendar test {t.date()} · sample {i:05d}\n'.encode())
            if i==1:
                put('from '+BASE)
                for path,content in [('README.md',TEMPLATE.encode()),('extend.py',Path(__file__).read_bytes())]:
                    put('M 100644 inline '+path)
                    data(content)
            put('')
        put('done')
        f.seek(0)
        subprocess.run(['git','fast-import','--quiet','--done'],stdin=f,check=True)

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    modes=parser.add_mutually_exclusive_group()
    for option in ['dry-run','pilot','build']:
        modes.add_argument('--'+option,action='store_true')
    args=parser.parse_args()
    before,extra=plan()
    total=before+extra
    for year in range(2014,2027):
        values=[v for d,v in total.items() if d.year==year]
        print(year,len(values),sum(values),min(values),max(values))
    times=list(stamps(extra))
    print('New',len(times),'Total',sum(total.values()),'Active days',len(total))
    if args.pilot or args.build:
        build(times[:5] if args.pilot else times)
