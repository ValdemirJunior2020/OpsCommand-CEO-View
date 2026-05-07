# server/app/exporter.py
from __future__ import annotations
from pathlib import Path
from typing import Any, Dict
import pandas as pd
from reportlab.lib import colors
from reportlab.lib.pagesizes import letter, landscape
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
from .models import GOOGLE_SHEET_TABS, TAB_HEADERS
from .utils import now_iso, read_json

CODE_GS_TEXT = r'''// google-sheet/Code.gs
const ALLOWED_TABS = [
  'Agents_Master','Utilization_Daily','Utilization_Hourly','Utilization_Agent_Status','Service_Calls_Hourly','Service_Calls_Daily','Service_Agent_Overview','Service_Queue_Summary','Schedule_Master','Schedule_Daily','Billable_Hours','Mapping_Coverage','Agent_Balance_Risk','Queue_Pressure_Risk','Break_Time_Risk','Available_Routing_Risk','Offline_Risk','Vendor_Targets','Vendor_Filter_Rules','Data_Source_Guide','Data_Quality_Audit','Import_History','Executive_Report','Red_Flags','Recommendations','Apps_Script_Config'
];
const ACTION_TAB_MAP = {
  getAgents:'Agents_Master', getUtilizationDaily:'Utilization_Daily', getUtilizationHourly:'Utilization_Hourly', getUtilizationAgentStatus:'Utilization_Agent_Status', getServiceCallsHourly:'Service_Calls_Hourly', getServiceCallsDaily:'Service_Calls_Daily', getServiceAgentOverview:'Service_Agent_Overview', getServiceQueueSummary:'Service_Queue_Summary', getSchedules:'Schedule_Master', getBillableHours:'Billable_Hours', getMappingCoverage:'Mapping_Coverage', getAgentBalanceRisk:'Agent_Balance_Risk', getQueuePressureRisk:'Queue_Pressure_Risk', getBreakTimeRisk:'Break_Time_Risk', getAvailableRoutingRisk:'Available_Routing_Risk', getOfflineRisk:'Offline_Risk', getVendorTargets:'Vendor_Targets', getVendorFilterRules:'Vendor_Filter_Rules', getDataQualityAudit:'Data_Quality_Audit', getImportHistory:'Import_History', getExecutiveReport:'Executive_Report', getRedFlags:'Red_Flags', getRecommendations:'Recommendations'
};
function doGet(e){
  try {
    const action = (e.parameter.action || 'health').trim();
    if (action === 'health') return jsonOut(health_());
    if (action === 'getTab') return jsonOut(getTab_(e.parameter.tab));
    if (action === 'getAgentCounts') return jsonOut(getAgentCounts_());
    if (action === 'getAgentMap') return jsonOut(getAgentMap_());
    if (action === 'getAllCore') return jsonOut(getAllCore_());
    if (ACTION_TAB_MAP[action]) return jsonOut(getTab_(ACTION_TAB_MAP[action]));
    return jsonOut({success:false,error:'Unknown action: '+action,allowed_actions:Object.keys(ACTION_TAB_MAP).concat(['health','getTab','getAgentCounts','getAgentMap','getAllCore'])});
  } catch(err) { return jsonOut({success:false,error:String(err),stack:err && err.stack ? err.stack : ''}); }
}
function jsonOut(obj){ return ContentService.createTextOutput(JSON.stringify(obj)).setMimeType(ContentService.MimeType.JSON); }
function ss_(){ return SpreadsheetApp.getActiveSpreadsheet(); }
function health_(){
  const ss=ss_(); const tabs=ss.getSheets().map(s=>s.getName());
  const missing=ALLOWED_TABS.filter(t=>tabs.indexOf(t)===-1);
  const counts={}; tabs.forEach(t=>{ if(ALLOWED_TABS.indexOf(t)>-1) counts[t]=Math.max(ss.getSheetByName(t).getLastRow()-1,0); });
  return {success:true, app:'OpsCommand CEO View', spreadsheet_id:ss.getId(), spreadsheet_name:ss.getName(), allowed_tabs:ALLOWED_TABS, existing_tabs:tabs, missing_tabs:missing, row_counts:counts, generated_at:new Date().toISOString()};
}
function getTab_(tab){
  if(!tab) return {success:false,error:'Missing tab parameter',allowed_tabs:ALLOWED_TABS};
  if(ALLOWED_TABS.indexOf(tab)===-1) return {success:false,error:'Tab not allowed: '+tab,allowed_tabs:ALLOWED_TABS};
  const sh=ss_().getSheetByName(tab);
  if(!sh) return {success:false,error:'Missing tab: '+tab,tab:tab,allowed_tabs:ALLOWED_TABS};
  const values=sh.getDataRange().getValues();
  if(values.length<1) return {success:true,tab:tab,row_count:0,headers:[],rows:[],source_metadata:{tab:tab}};
  const headers=values[0].map(h=>String(h).trim());
  const rows=[];
  for(let i=1;i<values.length;i++){
    if(values[i].join('').trim()==='') continue;
    const obj={};
    headers.forEach((h,c)=> obj[h]=normalize_(values[i][c]));
    rows.push(obj);
  }
  return {success:true,tab:tab,row_count:rows.length,headers:headers,rows:rows,source_metadata:{source:'Google Sheet / Apps Script',tab:tab,source_grain:inferGrain_(tab),imported_at:new Date().toISOString()}};
}
function getAllCore_(){
  const exec=getTab_('Executive_Report'); const risk=getTab_('Agent_Balance_Risk'); const queue=getTab_('Queue_Pressure_Risk'); const mapping=getTab_('Mapping_Coverage'); const dq=getTab_('Data_Quality_Audit'); const rec=getTab_('Recommendations'); const red=getTab_('Red_Flags');
  const summary={}; if(exec.rows){ exec.rows.forEach(r=> summary[r.metric]=asNumberMaybe_(r.value)); }
  const vendor=(mapping.rows||[]).map(r=>({vendor:r.vendor,roster_agents:asNumberMaybe_(r.roster_agents),tableau_agents:asNumberMaybe_(r.tableau_agents),matched_agents:asNumberMaybe_(r.matched_agents),risk_score:100-(asNumberMaybe_(r.match_pct)||0)*100}));
  return {success:true, data:{summary:summary, vendor:vendor, agent_risk:risk.rows||[], queue_pressure:queue.rows||[], mapping_coverage:mapping.rows||[], data_quality:dq.rows||[], recommendations:rec.rows||[], red_flags:red.rows||[], proof:{source_file:'Google Sheet', source_tab:'Executive_Report', source_row:'aggregate', source_grain:'dashboard core', imported_at:new Date().toISOString(), formula_used:'Frontend consumes Apps Script tabs; formulas stored in formula_used columns.', data_quality_status:'Google Sheet source of truth', confidence_score:summary.data_confidence_score||0.7}}};
}
function getAgentCounts_(){
  const agents=getTab_('Agents_Master'); if(!agents.success) return agents;
  const rows=agents.rows||[]; const byVendor={}; rows.forEach(r=>{ const v=normalizeVendor_(r.vendor_normalized||r.vendor||r.call_center); byVendor[v]=(byVendor[v]||0)+1; });
  return {success:true,total_agents:rows.length,active_agents:rows.filter(r=>String(r.status).toLowerCase().indexOf('active')>-1).length,agents_by_vendor:byVendor,source_metadata:agents.source_metadata};
}
function getAgentMap_(){ return getTab_('Mapping_Coverage'); }
function normalize_(v){ if(v instanceof Date) return Utilities.formatDate(v, Session.getScriptTimeZone(), 'yyyy-MM-dd HH:mm:ss'); if(typeof v==='number') return v; if(typeof v==='boolean') return v; const s=String(v||'').trim(); if(s.toLowerCase()==='true') return true; if(s.toLowerCase()==='false') return false; const n=Number(s.replace(/,/g,'')); if(s!=='' && !isNaN(n)) return n; return s; }
function asNumberMaybe_(v){ const n=Number(String(v||'').replace('%','').replace(',','')); return isNaN(n)?v:n; }
function normalizeVendor_(v){ const s=String(v||'').toLowerCase(); if(s.indexOf('buwelo')>-1) return 'Buwelo'; if(s.indexOf('wns')>-1) return 'WNS'; if(s.indexOf('concentrix')>-1) return 'Concentrix'; if(s.indexOf('teleperformance')>-1 || s.indexOf('tep')>-1) return 'TEP'; if(s.indexOf('telus')>-1 || s.indexOf('tus')>-1) return 'Telus'; return v || 'Unknown'; }
function inferGrain_(tab){ if(tab.indexOf('Hourly')>-1) return 'hourly'; if(tab.indexOf('Daily')>-1) return 'daily'; if(tab.indexOf('Agent')>-1) return 'agent-level'; if(tab.indexOf('Vendor')>-1) return 'vendor-level'; return 'tab-level'; }
'''

def code_gs_text() -> str:
    return CODE_GS_TEXT

def create_template(path: Path) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    with pd.ExcelWriter(path, engine='xlsxwriter') as writer:
        for tab in GOOGLE_SHEET_TABS:
            headers = TAB_HEADERS.get(tab, [])
            pd.DataFrame(columns=headers).to_excel(writer, sheet_name=tab[:31], index=False)
            ws = writer.sheets[tab[:31]]
            wb = writer.book
            header_fmt = wb.add_format({'bold': True, 'font_color': 'white', 'bg_color': '#0B4F8A', 'border': 1})
            note_fmt = wb.add_format({'text_wrap': True, 'font_color': '#0F172A'})
            for col, header in enumerate(headers):
                ws.write(0, col, header, header_fmt)
                ws.set_column(col, col, min(max(len(header)+2, 12), 32), note_fmt)
            ws.freeze_panes(1,0)
        pd.DataFrame({'Instruction':['Paste this workbook into Google Sheets, keep tab names, deploy Code.gs as Web App, then set VITE_APPS_SCRIPT_URL.']}).to_excel(writer, sheet_name='README', index=False)
    return path

def create_processed_excel(path: Path, data: Dict[str, Any]) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    tables=data.get('tables', {})
    with pd.ExcelWriter(path, engine='xlsxwriter') as writer:
        for tab in GOOGLE_SHEET_TABS:
            pd.DataFrame(tables.get(tab, []), columns=TAB_HEADERS.get(tab, [])).to_excel(writer, sheet_name=tab[:31], index=False)
            ws=writer.sheets[tab[:31]]; wb=writer.book
            ws.freeze_panes(1,0)
            fmt=wb.add_format({'bold':True,'font_color':'white','bg_color':'#07111F','border':1})
            for c,h in enumerate(TAB_HEADERS.get(tab, [])):
                ws.write(0,c,h,fmt); ws.set_column(c,c,min(max(len(h)+2,12),34))
    return path

def create_pdf(path: Path, data: Dict[str, Any]) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    styles=getSampleStyleSheet(); doc=SimpleDocTemplate(str(path), pagesize=landscape(letter))
    story=[Paragraph('OpsCommand CEO View — Executive Risk Report', styles['Title']), Paragraph(f'Generated: {now_iso()}', styles['Normal']), Spacer(1,12)]
    summary=data.get('summary', {})
    rows=[['Metric','Value']]+[[k, str(v)] for k,v in summary.items()]
    t=Table(rows, repeatRows=1)
    t.setStyle(TableStyle([('BACKGROUND',(0,0),(-1,0),colors.HexColor('#07111F')),('TEXTCOLOR',(0,0),(-1,0),colors.white),('GRID',(0,0),(-1,-1),0.4,colors.grey),('FONTNAME',(0,0),(-1,0),'Helvetica-Bold')]))
    story += [t, Spacer(1,16), Paragraph('Top Red Flags', styles['Heading2'])]
    red=data.get('red_flags', [])[:15]
    red_rows=[['Risk Area','Vendor','Agent','Score','Level','Action']]+[[r.get('risk_area'),r.get('vendor'),r.get('agent_name'),r.get('risk_score'),r.get('risk_level'),r.get('recommended_action')] for r in red]
    rt=Table(red_rows, repeatRows=1)
    rt.setStyle(TableStyle([('BACKGROUND',(0,0),(-1,0),colors.HexColor('#7F1D1D')),('TEXTCOLOR',(0,0),(-1,0),colors.white),('GRID',(0,0),(-1,-1),0.4,colors.grey),('FONTSIZE',(0,0),(-1,-1),8)]))
    story.append(rt)
    story.append(Spacer(1,12)); story.append(Paragraph('Leadership-safe warning: This is a coaching and validation signal, not a final disciplinary conclusion.', styles['Normal']))
    doc.build(story)
    return path
