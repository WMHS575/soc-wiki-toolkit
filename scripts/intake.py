from __future__ import annotations
import argparse, hashlib, json, os, re
from collections import Counter
from pathlib import Path
import yaml
from common import ROOT, slug, now, save, resource_policy

def main():
    p = argparse.ArgumentParser(description='Read-only game intake; no content generation')
    p.add_argument('--name', required=True)
    p.add_argument('--path', required=True)
    p.add_argument('--slug')
    p.add_argument('--max-files', type=int, default=500000)
    a = p.parse_args()
    source = Path(a.path).resolve(strict=True)
    if not source.is_dir():
        p.error('path must be an installation directory')
    candidate = re.sub('[^a-z0-9]+', '_', a.name.lower()).strip('_')[:50]
    game = slug(a.slug or candidate or ('game_' + hashlib.sha256(a.name.encode()).hexdigest()[:10]))
    work = ROOT / 'work' / game
    if (work / 'task.json').exists():
        previous = json.loads((work / 'task.json').read_text(encoding='utf-8'))
        if Path(previous['install_root']).resolve() != source or previous['name'] != a.name:
            p.error('slug already belongs to a different task; choose --slug')
    if ROOT.is_relative_to(source) or source.is_relative_to(work):
        p.error('game directory must not contain this toolkit or its own output')
    work.mkdir(parents=True, exist_ok=True)
    counts, candidates, errors, signals = Counter(), [], [], set()
    n = 0
    with (work / 'inventory.jsonl').open('w', encoding='utf-8') as out:
        for base, dirs, files in os.walk(source, followlinks=False, onerror=lambda e: errors.append(str(e))):
            dirs[:] = sorted(d for d in dirs if not (Path(base) / d).is_symlink())
            for name in sorted(files):
                file = Path(base) / name
                if file.is_symlink():
                    continue
                try:
                    info = file.stat()
                except OSError as e:
                    errors.append(str(e)); continue
                rel = file.relative_to(source).as_posix()
                ext = file.suffix.lower(); counts[ext or '(none)'] += 1
                low = rel.lower()
                if ext in {'.utoc','.ucas'} or '/content/paks/' in '/' + low:
                    signals.add('unreal')
                if name.lower() in {'unityplayer.dll','gameassembly.dll','global-metadata.dat'} or '_data/managed/' in low or '_data/data.unity3d' in low:
                    signals.add('unity')
                if ext == '.pck': signals.add('godot_candidate')
                if ext in {'.npk','.mpk','.mpkinfo'}: signals.add('custom_package')
                if ext == '.jar': signals.add('java_archive')
                row = {'path': rel, 'bytes': info.st_size, 'modified_ns': info.st_mtime_ns}
                out.write(json.dumps(row, ensure_ascii=False) + '\n')
                if ext in {'.pak','.utoc','.ucas','.pck','.npk','.mpk','.mpkinfo','.bundle','.assets','.jar','.apk','.csv','.json','.xml','.lua','.ini','.locres'} or any(x in low for x in ('localiz','language','global-metadata','assembly-csharp','version','manifest','data.unity3d')):
                    if len(candidates) < 5000: candidates.append(row)
                n += 1
                if n >= a.max_files: break
            if n >= a.max_files: break
    save(work / 'task.json', {'slug': game, 'name': a.name, 'install_root': str(source),
        'created_at': now(), 'engine_candidates': sorted(signals), 'file_count': n,
        'scan_capped': n >= a.max_files, 'extensions': dict(counts.most_common()),
        'candidate_files': candidates, 'errors': errors[:100], 'resource_policy': resource_policy()})
    for folder in ('raw','normalized','scripts','logs'):
        (work / folder).mkdir(exist_ok=True)
    target = ROOT / 'configs/games' / (game + '.yaml')
    target.parent.mkdir(parents=True, exist_ok=True)
    if not target.exists():
        target.write_text(yaml.safe_dump({'slug': game, 'name_zh': a.name, 'name_en': '', 'summary': ''},allow_unicode=True),encoding='utf-8')
    print(json.dumps({'slug': game, 'task': str(work / 'task.json'), 'engine_candidates': sorted(signals), 'file_count': n, 'scan_capped': n >= a.max_files},ensure_ascii=False,indent=2))

if __name__ == '__main__': main()
