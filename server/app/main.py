# server/app/main.py
from __future__ import annotations
import shutil
from pathlib import Path
from typing import List
from fastapi import FastAPI, File, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, JSONResponse, PlainTextResponse
from .parser import OpsParser
from .exporter import code_gs_text, create_pdf, create_processed_excel, create_template
from .models import GOOGLE_SHEET_TABS
from .utils import read_json, unzip_if_needed, now_iso

BASE_DIR = Path(__file__).resolve().parents[1]
UPLOAD_DIR = BASE_DIR / 'uploads'
PROCESSED_DIR = BASE_DIR / 'processed'
REPORTS_DIR = BASE_DIR / 'reports'
for d in [UPLOAD_DIR, PROCESSED_DIR, REPORTS_DIR]: d.mkdir(parents=True, exist_ok=True)

app = FastAPI(title='OpsCommand CEO View API', version='1.0.0')
app.add_middleware(CORSMiddleware, allow_origins=['*'], allow_credentials=True, allow_methods=['*'], allow_headers=['*'])

def current_data():
    return read_json(PROCESSED_DIR / 'opscommand_data.json', {'success': True, 'summary': {}, 'vendor': [], 'agent_risk': [], 'queue_pressure': [], 'mapping_coverage': [], 'data_quality': [], 'recommendations': [], 'red_flags': [], 'tables': {}, 'proof': {'source_file':'No files uploaded yet', 'source_tab':'none', 'confidence_score':0, 'data_quality_status':'waiting for upload'}})

@app.get('/api/health')
def health():
    return {'success': True, 'app':'OpsCommand CEO View', 'time': now_iso(), 'required_tabs': GOOGLE_SHEET_TABS}

@app.post('/api/upload')
async def upload(files: List[UploadFile] = File(...)):
    imported=[]
    for f in files:
        dest=UPLOAD_DIR / f.filename
        with dest.open('wb') as buffer: shutil.copyfileobj(f.file, buffer)
        imported.extend(unzip_if_needed(dest, UPLOAD_DIR / dest.stem))
    excel_paths=[p for p in imported if p.suffix.lower() in ['.xlsx','.xls']]
    parser=OpsParser(PROCESSED_DIR)
    data=parser.parse_files(excel_paths)
    return {'success': True, 'message': f'Parsed {len(excel_paths)} Excel file(s), every workbook tab and used cell was inspected.', 'files':[p.name for p in excel_paths], 'summary': data.get('summary'), 'proof': data.get('proof')}

@app.get('/api/files')
def files():
    return {'success': True, 'uploads':[p.name for p in UPLOAD_DIR.rglob('*') if p.is_file()], 'processed':[p.name for p in PROCESSED_DIR.glob('*') if p.is_file()]}

@app.get('/api/analysis/summary')
def summary(): return current_data()
@app.get('/api/analysis/vendor')
def vendor(): return {'success': True, 'data': current_data().get('vendor', [])}
@app.get('/api/analysis/agent-risk')
def agent_risk(): return {'success': True, 'data': current_data().get('agent_risk', [])}
@app.get('/api/analysis/queue-pressure')
def queue_pressure(): return {'success': True, 'data': current_data().get('queue_pressure', [])}
@app.get('/api/analysis/break-risk')
def break_risk(): return {'success': True, 'data': current_data().get('tables', {}).get('Break_Time_Risk', [])}
@app.get('/api/analysis/available-routing-risk')
def available_risk(): return {'success': True, 'data': current_data().get('tables', {}).get('Available_Routing_Risk', [])}
@app.get('/api/analysis/offline-risk')
def offline_risk(): return {'success': True, 'data': current_data().get('tables', {}).get('Offline_Risk', [])}
@app.get('/api/analysis/mapping-coverage')
def mapping(): return {'success': True, 'data': current_data().get('mapping_coverage', [])}
@app.get('/api/analysis/data-quality')
def quality(): return {'success': True, 'data': current_data().get('data_quality', [])}

@app.get('/api/export/google-sheet-template')
def google_sheet_template():
    path=create_template(REPORTS_DIR / 'OpsCommand_Google_Sheet_Template.xlsx')
    return FileResponse(path, filename=path.name)
@app.get('/api/export/code-gs')
def code_gs(): return PlainTextResponse(code_gs_text(), media_type='text/plain')
@app.get('/api/export/excel')
def processed_excel():
    path=create_processed_excel(REPORTS_DIR / 'OpsCommand_Processed_Data.xlsx', current_data())
    return FileResponse(path, filename=path.name)
@app.get('/api/export/pdf')
def pdf():
    path=create_pdf(REPORTS_DIR / 'OpsCommand_Executive_Report.pdf', current_data())
    return FileResponse(path, filename=path.name)
