import sys
import argparse, os, random, subprocess
from datetime import datetime, timedelta, timezone
from pathlib import Path

parser = argparse.ArgumentParser()
mode = parser.add_mutually_exclusive_group()
for option in ('dry-run', 'pilot', 'complete'):
    mode.add_argument('--' + option, action='store_true')
args = parser.parse_args()
start = datetime(2026, 1, 1, tzinfo=timezone.utc)
rng = random.Random(1782)
days = [start + timedelta(days=i) for i in range(363)]
active = [days[0], *rng.sample(days[1:-1], 316), days[-1]]
counts = dict.fromkeys(active, 1)
weights = [rng.uniform(.1, 2) for d in active]
for d in rng.choices(active, weights, k=1782-len(active)):
    counts[d] += 1
plan = []
for d in days:
    for j in range(counts.get(d, 0)):
        stamp = d + timedelta(hours=8, minutes=5*j)
        plan.append((stamp, f'[synthetic] calendar fixture {len(plan)+1:04d} / {d.date()}'))
if plan[-1][0] > datetime.now(timezone.utc):
    raise SystemExit('Future timestamp blocked')
print(len(plan), len(active), min(counts.values()), max(counts.values()), plan[-1][0], file=sys.stderr)
if not (args.pilot or args.complete):
    colors = ['161b22','0e4429','006d32','26a641','39d353']
    print('<svg xmlns="http://www.w3.org/2000/svg" width="910" height="220" style="background:#0d1117;font:14px sans-serif;fill:#ddd">')
    print('<text x="20" y="28">Синтетические данные · 2026 · 1 782 коммита · 318 из 363 дней</text>')
    for i,d in enumerate(days):
        n = counts.get(d,0)
        x,y = 46+16*((i+4)//7), 68+16*((i+4)%7)
        if d.day == 1:
            print(f'<text x="{x}" y="56">{d:%b}</text>')
        if i in (4,6,8):
            print(f'<text x="12" y="{y+12}">{d:%a}</text>')
        color = colors[sum(n>=k for k in (1,3,6,9))]
        print(f'<rect x="{x}" y="{y}" width="13" height="13" rx="2" fill="#{color}"><title>{d.date()} · {n}</title></rect>')
    print('<text x="46" y="205">Коммитов за день</text>')
    for i,label in enumerate(['0','1–2','3–5','6–8','9+']):
        print(f'<rect x="{190+i*65}" y="193" width="13" height="13" fill="#{colors[i]}"/><text x="{208+i*65}" y="205">{label}</text>')
    print('</svg>')
    raise SystemExit

def run(*cmd, **kw):
    return subprocess.check_output(cmd, text=True, **kw).strip()

def git(*cmd, **kw):
    return run('git', *cmd, **kw)

root = Path.cwd()
if (root.name != 'contribution-calendar-test' or not (root/'.git').is_dir()
    or git('rev-parse','--show-toplevel') != str(root) or git('branch','--show-current') != 'main'):
    raise SystemExit('Wrong repository')
name = 'zufarovvv'
if run('gh','api','user','--jq','.login') != name:
    raise SystemExit('Wrong account')
email = run('gh','api','user/emails','--jq','.[] | select(.primary and .verified) | .email')
if not email:
    raise SystemExit('No verified email')
with Path('.git/calendar.lock').open('x') as lock:
    try:
        if args.pilot:
            if git('for-each-ref') or git('ls-files'):
                raise SystemExit('Repository already initialized')
            git('add','README.md','generate.py')
        else:
            expected = [f'{int(t.timestamp())}|{int(t.timestamp())}|{email}|{s}' for t,s in plan[:5]]
            if git('status','--porcelain') or git('log','--reverse','--format=%at|%ct|%ae|%s').splitlines()!=expected:
                raise SystemExit('Expected exact clean five-commit pilot')
        for t,s in (plan[:5] if args.pilot else plan[5:]):
            env = os.environ.copy()
            for role in ('AUTHOR','COMMITTER'):
                env.update({f'GIT_{role}_{k}':v for k,v in
                            [('NAME',name),('EMAIL',email),('DATE',t.isoformat())]})
            git('commit','--allow-empty','-qm',s,env=env)
    finally:
        Path(lock.name).unlink()
