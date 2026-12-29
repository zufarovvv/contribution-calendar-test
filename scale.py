"""Prepare an offline synthetic dataset in a disposable bare clone. No push."""
import argparse, random, json, subprocess, tempfile
from datetime import date,datetime,timedelta,timezone
from pathlib import Path
from collections import Counter

BASE='cfee4059160c796ac6f7394421523069b029e93c'
HERE=Path(__file__).resolve().parent
YEARS=range(2014,2027)
USER='zufarovvv'

def git(*args):
    return subprocess.check_output(['git',*args],text=True).strip()

def plan():
    before=Counter(date.fromisoformat(d) for d in git('log','--format=%as',BASE).splitlines())
    if sum(before.values())!=24565 or len(before)!=4141:
        raise SystemExit('Incorrect baseline')
    total=before.copy()
    for y in YEARS:
        rng=random.Random(50000+y)
        days=sorted(d for d in before if d.year==y)
        target=5000 if y==2026 else 3750
        # Vary intensity, favouring early months on the last chart.
        weights=[rng.uniform(.2,1.8)+(1.6 if y==2026 and d.month<=6 else 0) for d in days]
        for d in rng.choices(days,weights,k=target-sum(before[d] for d in days)):
            total[d]+=1
    return before,total

def daily(counts,y):
    start=date(y,1,1)
    end=date(y,12,29) if y==2026 else date(y,12,31)
    return [counts[start+timedelta(days=i)] for i in range((end-start).days+1)]

def svg(y,values):
    swatches=['#161b22','#0e4429','#006d32','#26a641','#39d353']
    active=sum(bool(v) for v in values)
    out=['<svg xmlns="http://www.w3.org/2000/svg" width="950" height="230" viewBox="0 0 950 230" font-family="Arial, sans-serif" font-size="14" fill="#e6edf3">',
         '<rect width="950" height="230" rx="10" fill="#0d1117"/>',
         f'<text x="23" y="30" font-weight="bold">Синтетические данные · {y} · {sum(values):,} коммитов · {active} из {len(values)} дней</text>'.replace(',',' ')]
    start=date(y,1,1)
    for i,v in enumerate(values):
        d=start+timedelta(days=i)
        col,row=divmod((start.weekday()+1)%7+i,7)
        x=62+16*col
        if d.day==1:
            out.append(f'<text x="{x}" y="58">{d:%b}</text>')
        if i<7 and row in (1,3,5):
            out.append(f'<text x="21" y="{82+16*row}">{d:%a}</text>')
        shade=swatches[sum(v>=k for k in [1,7,11,15])]
        out.append(f'<rect x="{x}" y="{70+16*row}" width="13" height="13" rx="2" fill="{shade}"><title>{d} · {v}</title></rect>')
    out.append('<text x="62" y="210">Коммитов за день</text>')
    for i,s in enumerate(['0','1–6','7–10','11–14','15+']):
        x=216+i*85
        out.append(f'<rect x="{x}" y="198" width="13" height="13" rx="2" fill="{swatches[i]}"/><text x="{x+21}" y="210">{s}</text>')
    return '\n'.join(out+['</svg>\n'])

def readme(last,counts):
    years=range(last,2013,-1)
    n=sum(v for d,v in counts.items() if d.year<=last)
    text=['# Календарь тестовых коммитов','',
          f'**{n:,} синтетических коммитов** за 2014–{last} годы. Все даты смоделированы в UTC, включая даты до регистрации аккаунта. Это тестовые данные для проверки календаря GitHub.'.replace(',',' ',1),
          '', ' · '.join(f'[{y}](#{y})' for y in years),'',
          'Единая шкала показывает число тестовых коммитов за день. GitHub самостоятельно рассчитывает оттенки и список лет в профиле.','']
    for y in years:
        text.extend([f'## {y}','','![Синтетические данные за '+str(y)+f' год](calendars/{y}.svg)','',
                     f'[Открыть {y} год в профиле](https://github.com/{USER}?tab=overview&from={y}-01-01&to={y}-12-31)',''])
    if last==2026:
        text+=['## Проверка и воспроизведение','',
               'Для точных значений по дням откройте [JSON](calendars/daily.json). Каждый массив начинается с 1 января. Последняя дата — 29 декабря 2026 года.',
               '', 'Для проверки локальной истории выполните `python3 scale.py --verify`. Команда `python3 scale.py --dry-run` выводит план без записи. Для пробного запуска используйте `--pilot` только в отдельном bare-клоне исходной версии `'+BASE+'`. Для полной сборки используйте `--build` в новом таком клоне. Скрипт не отправляет изменения. Предыдущие этапы описаны в generate.py и extend.py.',
               '', '## Дополнительный календарь в Chrome','',
               'Скачайте репозиторий через Code → Download ZIP и распакуйте. В chrome://extensions включите режим разработчика, выберите «Загрузить распакованное расширение» и укажите папку chrome. Откройте профиль zufarovvv заново. Расширение показывает помеченную тестовую панель только в вашем браузере, сохраняет исходный график и не отправляет данные. Для удаления отключите расширение.','']
    return '\n'.join(text)

def build(extra,total,pilot):
    if git('rev-parse','--is-bare-repository')!='true' or git('symbolic-ref','HEAD')!='refs/heads/main' or git('rev-parse','main')!=BASE:
        raise SystemExit('Expected a fresh bare clone of the exact baseline')
    email=git('log','-1','--format=%ae',BASE)
    times=[datetime(d.year,d.month,d.day,11,tzinfo=timezone.utc)+timedelta(minutes=j)
           for d,n in sorted(extra.items()) for j in range(n)]
    if times[-1]>datetime.now(timezone.utc) or len(times)!=25435:
        raise SystemExit('Incorrect date or count')
    if pilot: times=times[:5]
    with tempfile.TemporaryFile() as stream:
        def put(s):
            stream.write((s+'\n').encode())
        def data(b):
            put('data '+str(len(b)))
            stream.write(b+b'\n')
        def file(name,b):
            put('M 100644 inline '+name)
            data(b)
        for i,t in enumerate(times,1):
            y=t.year
            put('commit refs/heads/main')
            for role in ('author','committer'):
                put(f'{role} {USER} <{email}> {int(t.timestamp())} +0000')
            data(f'[synthetic] Calendar series {t.date()} · {i:05d}\n'.encode())
            if i==1: put('from '+BASE)
            if not pilot and (i==len(times) or times[i].year!=y):
                file(f'calendars/{y}.svg',svg(y,daily(total,y)).encode())
                file('README.md',readme(y,total).encode())
                if y==2026:
                    file('scale.py',Path(__file__).read_bytes())
                    file('calendars/daily.json',json.dumps({y:daily(total,y) for y in YEARS}).encode())
                    for item in ('manifest.json','panel.js','data.js'):
                        file('chrome/'+item,(HERE/'chrome'/item).read_bytes())
            put('')
        put('done')
        stream.seek(0)
        subprocess.run(['git','fast-import','--done','--quiet'],stdin=stream,check=True)

def verify(total):
    actual=Counter()
    unique=set()
    subjects=set()
    email=git('log','-1','--format=%ae',BASE)
    for row in git('log','main','--format=%at|%ct|%an|%cn|%ae|%ce|%s').splitlines():
        a,c,n,m,e,f,s=row.split('|')
        t=datetime.fromtimestamp(int(a),timezone.utc)
        if not (a==c and n==m==USER and e==f==email and a not in unique and s.startswith('[synthetic]') and s not in subjects and str(t.date()) in s and t<=datetime.now(timezone.utc)):
            raise SystemExit('Invalid fixture '+s)
        unique.add(a)
        subjects.add(s)
        actual[t.date()]+=1
    if actual!=total or len(unique)!=50000 or git('rev-parse','main~25435')!=BASE:
        raise SystemExit('Unexpected history')
    payload=json.loads(git('show','main:calendars/daily.json'))
    for y in YEARS:
        vals=daily(total,y)
        if payload[str(y)]!=vals or git('show',f'main:calendars/{y}.svg')!=svg(y,vals).strip():
            raise SystemExit('Calendar mismatch')
    print('Verified 50,000 synthetic commits and 13 charts')

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    modes=p.add_mutually_exclusive_group()
    for option in ['dry-run','pilot','build','verify']:
        modes.add_argument('--'+option,action='store_true')
    args=p.parse_args()
    before,total=plan()
    for y in YEARS:
        v=daily(total,y)
        print(y,sum(v),sum(map(bool,v)),max(v))
    if args.verify:verify(total)
    if args.pilot or args.build:build(total-before,total,args.pilot)
