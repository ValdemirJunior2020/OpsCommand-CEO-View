# server/app/utils.py
from __future__ import annotations
import json, math, os, re, zipfile
from datetime import datetime, date, time
from pathlib import Path
from typing import Any, Dict
import pandas as pd

VENDOR_ALIASES = {
    'buwelo':'Buwelo','wns':'WNS','concentrix':'Concentrix','tep':'TEP','teleperformance':'TEP','telus':'Telus','tus':'Telus'
}

def now_iso() -> str:
    return datetime.utcnow().replace(microsecond=0).isoformat() + 'Z'

def safe_float(value: Any, default: float = 0.0) -> float:
    try:
        if value is None or value == '': return default
        if isinstance(value, str): value=value.replace('%','').replace(',','').strip()
        if value in ['Grand Total','Total']: return default
        f=float(value)
        if math.isnan(f) or math.isinf(f): return default
        return f
    except Exception: return default

def safe_str(value: Any) -> str:
    if value is None: return ''
    if isinstance(value, float) and math.isnan(value): return ''
    return str(value).strip()

def normalize_vendor(*values: Any) -> str:
    text=' '.join(safe_str(v).lower() for v in values if safe_str(v))
    for key,val in VENDOR_ALIASES.items():
        if key in text: return val
    return 'Unknown'

def normalize_header(s: Any) -> str:
    s=safe_str(s).lower().strip()
    s=re.sub(r'[^a-z0-9]+','_',s).strip('_')
    return s

def risk_level(score: float) -> str:
    if score >= 80: return 'Critical'
    if score >= 55: return 'High Risk'
    if score >= 30: return 'Needs Review'
    return 'Healthy'

def save_json(path: Path, data: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, indent=2, default=str), encoding='utf-8')

def read_json(path: Path, default: Any) -> Any:
    if not path.exists(): return default
    return json.loads(path.read_text(encoding='utf-8'))

def unzip_if_needed(upload_path: Path, target_dir: Path) -> list[Path]:
    target_dir.mkdir(parents=True, exist_ok=True)
    if upload_path.suffix.lower() == '.zip':
        out=[]
        with zipfile.ZipFile(upload_path) as z:
            for member in z.namelist():
                if member.lower().endswith(('.xlsx','.xls')) and not member.startswith('__MACOSX'):
                    z.extract(member, target_dir)
                    out.append(target_dir / member)
        return out
    return [upload_path]
