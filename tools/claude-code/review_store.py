#!/usr/bin/env python3
# живе доки: агенти Lens кличуть інші моделі (Sol, аудити Haiku · Sonnet · Opus, іспит) і їхні сирі звіти потрібні наступному агенту.
# Сховище звітів моделей у репо (Konst S74 12.12.2026: «щоб не губилось при скиді контейнера, шляхи видимі, але без кладовища»).
# Форма: <репо>/reviews/INDEX.md — рядок на звіт (дата · вид · модель · предмет · вирок · де); файли — reviews/<вид>/<дата>_<тема>.md.
# Без кладовища: `prune` прибирає з робочого дерева файли старші за N днів (типово 30), а рядок INDEX лишається з адресою
#   `шлях@SHA` — агент дістає `git show SHA:шлях`. Git і так тримає все; INDEX — карта, теки — лише свіже.
# Світ (12.12.2026): вендори мультиагентних конвеєрів пишуть звіт рецензента файлом на прогін (review.md / *.json, zencoder ·
#   augmentcode); беремо файл на прогін + індекс; не беремо зберігання всього в робочому дереві назавжди — Konst: «не хочу кладовища».
# Звіт — у репо рецензованих файлів (продукт приватний — його звіти там; ядро публічне — лише звіти про ядро).
# Запуск: review_store.py save <репо> <вид> <файл> --model M --subject "предмет" [--verdict "прийнято N · відхилено M"]
#         review_store.py prune <репо> [--days 30]      review_store.py check <репо>      review_store.py selftest
# Види: xreview (Sol) · audit (аудит правил) · exam (іспит нового агента) · other.
import argparse, datetime as dt, os, re, shutil, subprocess, sys, tempfile
from pathlib import Path

KINDS = ('xreview', 'audit', 'exam', 'other')
HEAD = ('# Звіти моделей — карта\n\n> живе доки: репо кличе інші моделі. Прилад — `lens-governance:tools/claude-code/review_store.py`.\n'
        '> Рядок на звіт. «де» — файл у `reviews/` або `шлях@SHA` (прибрано `prune`, дістати: `git show SHA:шлях`).\n'
        '> Читати: спершу цей індекс (греп за предметом чи датою), файл — лише коли треба дослівно.\n\n'
        '| дата | вид | модель | предмет | вирок | де |\n|---|---|---|---|---|---|\n')
ROW = re.compile(r'^\| (\d{4}-\d{2}-\d{2}) \| (\w+) \| (.*?) \| (.*?) \| (.*?) \| (.*?) \|$')


def slug(s):
    s = re.sub(r'[^\w-]+', '-', s.lower(), flags=re.U).strip('-')
    return s[:48] or 'report'


def cell(s):
    return str(s).replace('|', '/').replace('\n', ' ').strip()


def index(repo):
    p = Path(repo, 'reviews', 'INDEX.md')
    if not p.exists():
        p.parent.mkdir(parents=True, exist_ok=True); p.write_text(HEAD, encoding='utf-8')
    return p


def save(repo, kind, src, model, subject, verdict='☐ — вироки у файлі', today=None):
    if kind not in KINDS:
        raise ValueError(f'вид {kind} — один з {KINDS}')
    today = today or dt.date.today().isoformat()
    d = Path(repo, 'reviews', kind); d.mkdir(parents=True, exist_ok=True)
    dst = d / f'{today}_{slug(subject)}.md'
    n = 2
    while dst.exists():
        dst = d / f'{today}_{slug(subject)}-{n}.md'; n += 1
    body = Path(src).read_text(encoding='utf-8', errors='replace')
    dst.write_text(f'<!-- живе доки: рядок у reviews/INDEX.md; prune — з дерева через 30 днів (шлях@SHA) · {kind} · {model} · {today} · {cell(subject)} -->\n\n{body}', encoding='utf-8')
    rel = dst.relative_to(repo).as_posix()
    with index(repo).open('a', encoding='utf-8') as f:
        f.write(f'| {today} | {kind} | {cell(model)} | {cell(subject)} | {cell(verdict)} | `{rel}` |\n')
    return rel


def git(repo, *a):
    return subprocess.run(['git', '-C', str(repo), *a], capture_output=True, text=True)


def prune(repo, days=30, today=None):
    today = dt.date.fromisoformat(today) if today else dt.date.today()
    p = index(repo); out, moved = [], []
    head = git(repo, 'rev-parse', '--short=12', 'HEAD').stdout.strip()
    for line in p.read_text(encoding='utf-8').split('\n'):
        m = ROW.match(line)
        if m and m.group(6).startswith('`') and '@' not in m.group(6):
            rel = m.group(6).strip('`')
            age = (today - dt.date.fromisoformat(m.group(1))).days
            tracked = git(repo, 'ls-files', '--error-unmatch', rel).returncode == 0
            pending = m.group(5).startswith('☐') or '| ☐ |' in Path(repo, rel).read_text(encoding='utf-8', errors='replace') if Path(repo, rel).exists() else False
            if age > days and tracked and head and not pending:   # без вироків — не ховаємо (аудит Sonnet №10)
                ok = git(repo, 'cat-file', '-e', f'HEAD:{rel}').returncode == 0 and git(repo, 'rm', '-q', rel).returncode == 0
                if ok:
                    moved.append(rel); line = line[: line.rfind('| `')] + f'| `{rel}@{head}` |'
        out.append(line)
    p.write_text('\n'.join(out), encoding='utf-8')
    return moved


def check(repo):
    p = Path(repo, 'reviews', 'INDEX.md')
    if not p.exists():
        return []
    bad = []
    for line in p.read_text(encoding='utf-8').split('\n'):
        m = ROW.match(line)
        if not m:
            continue
        where = m.group(6).strip('`')
        if '@' not in where and not Path(repo, where).exists():
            bad.append(f'✗ INDEX → нема файла {where}')
        if m.group(5).startswith('☐') and '@' not in where and Path(repo, where).exists():
            bad.append(f'⚠ вироки не заповнено: {where} (стовпець «вирок» і таблиця вироків у файлі)')
    due = [m.group(6) for line in p.read_text(encoding='utf-8').split('\n') if (m := ROW.match(line)) and '@' not in m.group(6)
           and not m.group(5).startswith('☐') and (dt.date.today() - dt.date.fromisoformat(m.group(1))).days > 30]
    if due:
        bad.append(f'⚠ звітів старших за 30 днів: {len(due)} → python3 <ядро>/tools/claude-code/review_store.py prune {repo} і коміт (у INDEX лишиться шлях@SHA)')
    return bad


def selftest():
    ok = bad = 0
    def t(name, cond):
        nonlocal ok, bad
        ok, bad = (ok + 1, bad) if cond else (ok, bad + 1)
        print(('✓ ' if cond else '✗ ') + name)
    with tempfile.TemporaryDirectory() as td:
        r = Path(td, 'repo'); r.mkdir()
        for c in (['init', '-q'], ['config', 'user.email', 't@t'], ['config', 'user.name', 't']):
            git(r, *c)
        src = Path(td, 'src.md'); src.write_text('звіт', encoding='utf-8')
        a = save(r, 'xreview', src, 'Sol medium', 'шов | тема', today='2026-10-01', verdict='прийнято 2')
        b = save(r, 'audit', src, 'Sonnet high', 'шов | тема', today='2026-12-12', verdict='прийнято 3')
        c = save(r, 'audit', src, 'Sonnet high', 'шов | тема', today='2026-12-12', verdict='прийнято 1')
        t('файл і рядок INDEX', Path(r, a).exists() and a in Path(r, 'reviews/INDEX.md').read_text())
        t('| у предметі не ламає таблицю', all(ROW.match(l) for l in Path(r, 'reviews/INDEX.md').read_text().split('\n') if l.startswith('| 20')))
        t('той самий предмет того дня — новий файл', b != c)
        save(r, 'exam', src, 'Haiku', 'іспит', today='2026-12-12')
        t('check: незаповнені вироки — ⚠', any('вироки не заповнено' in x for x in check(r)))
        try:
            save(r, 'nonsense', src, 'm', 's'); t('невідомий вид — відмова', False)
        except ValueError:
            t('невідомий вид — відмова', True)
        git(r, 'add', '-A'); git(r, 'commit', '-qm', 'x')
        old = save(r, 'other', src, 'm', 'без вироків', today='2026-09-01'); git(r, 'add', '-A'); git(r, 'commit', '-qm', 'y')
        Path(r, 'reviews/INDEX.md').write_text(Path(r, 'reviews/INDEX.md').read_text().replace('| m | без вироків | ☐ — вироки у файлі |', '| m | без вироків | прийнято 1 |'))
        Path(r, old).write_text('| 1 | ☐ | |', encoding='utf-8'); git(r, 'commit', '-qam', 'z')
        moved = prune(r, 30, today='2026-12-12')
        t('prune: файл з ☐ у вироках не ховає', Path(r, old).exists())
        idx = Path(r, 'reviews/INDEX.md').read_text()
        t('prune: старе прибрано з дерева', moved == [a] and not Path(r, a).exists())
        sha = re.search(re.escape(a) + r'@(\w+)', idx)
        t('prune: рядок лишився з шлях@SHA', bool(sha))
        t('git show дістає прибране', sha and git(r, 'show', f'{sha.group(1)}:{a}').stdout.endswith('звіт'))
        t('свіже не чіпає', Path(r, b).exists())
        Path(r, b).unlink()
        t('check: INDEX на зниклий файл — ✗', any(x.startswith('✗') for x in check(r)))
        save(r, 'other', src, 'm', 'старий з вироком', today='2026-01-01', verdict='прийнято 1')
        t('check: старше 30 днів з вироком — ⚠ prune', any('prune' in x for x in check(r)))
    print(f'selftest {ok}/{ok + bad}')
    return 1 if bad else 0


def main():
    p = argparse.ArgumentParser(description='сховище звітів моделей у репо')
    sp = p.add_subparsers(dest='cmd', required=True)
    s = sp.add_parser('save'); s.add_argument('repo'); s.add_argument('kind'); s.add_argument('file')
    s.add_argument('--model', required=True); s.add_argument('--subject', required=True); s.add_argument('--verdict', default='☐ — вироки у файлі')
    pr = sp.add_parser('prune'); pr.add_argument('repo'); pr.add_argument('--days', type=int, default=30)
    c = sp.add_parser('check'); c.add_argument('repo')
    sp.add_parser('selftest')
    a = p.parse_args()
    if a.cmd == 'save':
        print(save(a.repo, a.kind, a.file, a.model, a.subject, a.verdict))
    elif a.cmd == 'prune':
        m = prune(a.repo, a.days); print(f'прибрано з дерева {len(m)} (рядки INDEX — з шлях@SHA)'); [print('  ' + x) for x in m]
    elif a.cmd == 'check':
        r = check(a.repo); [print(x) for x in r]; print('✓ reviews/INDEX' if not r else ''); sys.exit(1 if any(x.startswith('✗') for x in r) else 0)
    else:
        sys.exit(selftest())


if __name__ == '__main__':
    main()
