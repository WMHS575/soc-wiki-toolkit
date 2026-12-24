from __future__ import annotations
import json, os, re
from pathlib import Path
from datetime import datetime, timezone, timedelta

ROOT = Path(__file__).resolve().parents[1]
SLUG = re.compile(r'^[a-z0-9][a-z0-9_-]{0,63}$')

def slug(value):
    if not SLUG.fullmatch(value):
        raise ValueError('slug must use lower-case ASCII letters, digits, underscores or hyphens')
    return value

def now():
    return datetime.now(timezone(timedelta(hours=8))).isoformat()

def save(path, value):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_suffix(path.suffix + '.tmp')
    temporary.write_text(json.dumps(value, ensure_ascii=False, indent=2), encoding='utf-8')
    os.replace(temporary, path)

def load_task(game):
    return json.loads((ROOT / 'work' / slug(game) / 'task.json').read_text(encoding='utf-8'))

def safe_target(root, relative):
    root = Path(root).resolve()
    relative = str(relative).replace('\\', '/')
    if ':' in relative or relative.startswith('/'):
        raise ValueError('absolute archive path rejected')
    target = (root / relative).resolve()
    if not target.is_relative_to(root):
        raise ValueError('path escapes output directory')
    return target

def resource_policy():
    import psutil
    hour = datetime.now(timezone(timedelta(hours=8))).hour
    cores = os.cpu_count() or 1
    offpeak = 3 <= hour < 9
    workers = cores if offpeak else max(1, min(cores // 2, cores - 2))
    free = psutil.virtual_memory().available / psutil.virtual_memory().total
    return {'time': now(), 'offpeak': offpeak, 'logical_cores': cores,
            'recommended_max_workers': workers, 'available_memory_fraction': round(free, 3),
            'pause_heavy_work': free < (0.1 if offpeak else 0.2)}
