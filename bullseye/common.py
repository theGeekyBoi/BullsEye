from __future__ import annotations

import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
CACHE = ROOT / 'data_local/final_system'
OUT = ROOT / 'results/final_system'
MODELS = ROOT / 'models/final_system'
KEYS = ['ticker', 'prediction_date']
SEED = 5424


def clean(value):
    if isinstance(value, dict): return {str(k): clean(v) for k, v in value.items()}
    if isinstance(value, (list, tuple)): return [clean(v) for v in value]
    if isinstance(value, Path): return str(value)
    if isinstance(value, np.integer): return int(value)
    if isinstance(value, (float, np.floating)): return float(value) if np.isfinite(value) else None
    if isinstance(value, np.ndarray): return clean(value.tolist())
    return value


def write_json(path, value):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(clean(value), indent=2, allow_nan=False) + '\n', encoding='utf-8')


def digest(path):
    with open(path, 'rb') as f: return hashlib.file_digest(f, 'sha256').hexdigest()


def event(stage, message, **details):
    OUT.mkdir(parents=True, exist_ok=True)
    item = {'utc': datetime.now(timezone.utc).isoformat(), 'stage': stage,
            'message': message, **details}
    with (OUT / 'events.jsonl').open('a', encoding='utf-8') as f:
        f.write(json.dumps(clean(item), allow_nan=False) + '\n')
    print(f'[{stage}] {message}', flush=True)


def prediction_frame(keys, name, values):
    result = keys[KEYS].copy()
    result['model_name'] = name
    result['predicted_excess_return'] = values
    return result
