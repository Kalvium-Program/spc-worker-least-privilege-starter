"""Worker access test for the practice preview worker.

  python3 worker_access.py test     try one team-a read and one team-b read as the worker, log both
  python3 worker_access.py check    check your permission file and results, write result-check.log
  python3 worker_access.py reset    put the original permission file back (save your notes first)

The worker may read a file only if its folder matches an entry in worker-permissions.json "can_read".
`storage/*` means every folder. `storage/team-a` means only that folder.
Standard library only. Synthetic files only. Local practice: no cloud provider is involved.
"""
import fnmatch, json, shutil, sys
from datetime import datetime, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent
PERMS, ORIG, LOG = HERE / 'worker-permissions.json', HERE / '.original-permissions.json', HERE / 'worker-access.log'
TESTS = [('storage/team-a/report-1.txt', 'own team'), ('storage/team-b/report-1.txt', 'other team')]


def load():
    try:
        p = json.loads(PERMS.read_text())
    except json.JSONDecodeError as e:
        sys.exit(f'worker-permissions.json is not valid JSON: {e.msg} on line {e.lineno}. Compare it with the hint sheet.')
    rules = p.get('can_read')
    if not isinstance(rules, list) or not all(isinstance(r, str) for r in rules):
        sys.exit('"can_read" must be a list of folder patterns, for example ["storage/team-a"].')
    return p, rules


def allowed(rules, path):
    folder = str(Path(path).parent)
    return any(fnmatch.fnmatchcase(folder, r.rstrip('/')) for r in rules)


def readable(rules):
    return sorted(str(f.relative_to(HERE)) for f in (HERE / 'storage').rglob('*.txt') if allowed(rules, f.relative_to(HERE)))


def test():
    p, rules = load()
    stamp = datetime.now(timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')
    scope = ','.join(rules) or 'none'
    lines = []
    for path, kind in TESTS:
        ok = allowed(rules, path) and (HERE / path).exists()
        lines.append(f'{stamp} identity={p.get("identity")} can_read={scope} file={path} ({kind}) result={"ALLOWED" if ok else "DENIED"}')
    reach = readable(rules)
    lines.append(f'{stamp} summary can_read={scope} files_readable={len(reach)} folders={",".join(sorted({str(Path(f).parent.name) for f in reach})) or "none"}')
    with LOG.open('a') as f:
        f.write('\n'.join(lines) + '\n')
    print('\n'.join(lines))


def check():
    p, rules = load()
    out = ['LOCAL RESULT · Worker least-privilege check', f'Identity: {p.get("identity")}', f'can_read now: {rules}', '']
    ok = []

    def res(name, passed):
        ok.append(passed)
        out.append(f'{name}: {"Pass" if passed else "Fail"}')
    log = LOG.read_text().splitlines() if LOG.exists() else []
    summaries = [l for l in log if ' summary ' in l]
    res('A "before" test was run with access to every folder', any('folders=team-a,team-b,team-c' in l for l in summaries))
    res('Worker can read team-a now', allowed(rules, 'storage/team-a/report-1.txt'))
    res('Worker cannot read team-b now', not allowed(rules, 'storage/team-b/report-1.txt'))
    res('Worker cannot read team-c now', not allowed(rules, 'storage/team-c/report-1.txt'))
    res('An "after" test was run with the current permission file', bool(summaries) and f'can_read={",".join(rules) or "none"} ' in summaries[-1])
    out += ['', f'Files the worker can read now: {len(readable(rules))} of {len(list((HERE / "storage").rglob("*.txt")))}',
            '', f'Overall: {"Pass" if all(ok) else "Fail"}', '', 'This checks a local practice permission file. It does not test a cloud provider.']
    text = '\n'.join(out) + '\n'
    (HERE / 'result-check.log').write_text(text)
    print(text, end='')


if __name__ == '__main__':
    cmd = sys.argv[1:2]
    if cmd == ['test']:
        test()
    elif cmd == ['check']:
        check()
    elif cmd == ['reset']:
        shutil.copy(ORIG, PERMS); print('worker-permissions.json reset to the original (every folder).')
    else:
        sys.exit(__doc__)
