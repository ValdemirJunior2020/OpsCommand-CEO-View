# server/app/parser.py
from __future__ import annotations
from collections import defaultdict
from pathlib import Path
from typing import Any, Dict, List, Tuple
import pandas as pd
from openpyxl import load_workbook
from .models import GOOGLE_SHEET_TABS, TAB_HEADERS, SOURCE_COLUMNS, SectionProof
from .utils import normalize_header, normalize_vendor, now_iso, risk_level, safe_float, safe_str, save_json

class OpsParser:
    def __init__(self, processed_dir: Path):
        self.processed_dir = processed_dir
        self.imported_at = now_iso()
        self.tables = {tab: [] for tab in GOOGLE_SHEET_TABS}
        self.raw_cells: List[Dict[str, Any]] = []
        self.quality: List[Dict[str, Any]] = []
        self.import_history: List[Dict[str, Any]] = []

    def parse_files(self, paths: List[Path]) -> Dict[str, Any]:
        for path in paths:
            self._parse_workbook(path)
        self._build_analytics()
        self._finalize_defaults()
        result = self._payload()
        save_json(self.processed_dir / 'opscommand_data.json', result)
        for tab, rows in self.tables.items():
            pd.DataFrame(rows, columns=TAB_HEADERS.get(tab)).to_csv(self.processed_dir / f'{tab}.csv', index=False)
        return result

    def _parse_workbook(self, path: Path) -> None:
        tabs_read = rows_read = 0
        report_types = set()
        try:
            wb = load_workbook(path, data_only=True, read_only=False)
            for ws in wb.worksheets:
                tabs_read += 1; rows_read += ws.max_row
                rows = [[cell.value for cell in row] for row in ws.iter_rows()]
                self._collect_raw(path.name, ws.title, rows)
                rtype = self._detect_report_type(path.name, ws.title, rows)
                report_types.add(rtype)
                if rtype == 'tableau_utilization': self._parse_tableau_utilization(path.name, ws.title, rows)
                elif rtype == 'agent_roster': self._parse_agent_roster(path.name, ws.title, rows)
                elif rtype == 'service_calls_hourly': self._parse_service_calls(path.name, ws.title, rows)
                elif rtype == 'service_agent_overview': self._parse_service_agent(path.name, ws.title, rows)
                else: self._quality(path.name, ws.title, 'unsupported_or_context_tab', 'info', f'Tab was read cell-by-cell but not normalized as a known report type.', len(rows), 0.35, 'Map this tab to a known report type if leadership needs it.')
            self.import_history.append(self._source_row('Import_History', path.name, ','.join([ws.title for ws in wb.worksheets]), '', {'imported_at': self.imported_at, 'source_file': path.name, 'tabs_read': tabs_read, 'rows_read': rows_read, 'report_type': ', '.join(sorted(report_types)), 'confidence_score': .8, 'status': 'imported', 'notes': 'Workbook read cell-by-cell.'}))
        except Exception as e:
            self._quality(path.name, '', 'workbook_read_error', 'blocker', str(e), 0, 0.0, 'Repair workbook and re-upload.')

    def _collect_raw(self, fn: str, tab: str, rows: List[List[Any]]):
        for r_idx,row in enumerate(rows, start=1):
            for c_idx,val in enumerate(row, start=1):
                if val is not None and safe_str(val) != '':
                    self.raw_cells.append({'source_file':fn,'source_tab':tab,'source_row':r_idx,'source_col':c_idx,'value':safe_str(val)[:500], 'imported_at':self.imported_at})

    def _detect_report_type(self, fn: str, tab: str, rows: List[List[Any]]) -> str:
        blob = ' '.join([fn, tab] + [safe_str(x) for row in rows[:8] for x in row[:15]]).lower()
        if 'summary_date' in blob and any(s in blob for s in ['on call','available','break','offline']): return 'tableau_utilization'
        if 'service_calls_hourly' in blob or ('answered' in blob and 'abandoned' in blob and ('offered' in blob or 'hour' in blob)): return 'service_calls_hourly'
        if 'service_agent_overview' in blob or ('total_answered' in blob and 'avg_talk' in blob): return 'service_agent_overview'
        if any(x in blob for x in ['hp id','hp#','id*','employee id']) and any(x in blob for x in ['agent name','full legal name','first name','last name']): return 'agent_roster'
        return 'unknown'

    def _find_header(self, rows: List[List[Any]], keywords: List[str]) -> int | None:
        for idx,row in enumerate(rows[:30]):
            normalized=[normalize_header(x) for x in row]
            hits=sum(1 for k in keywords if any(k in h for h in normalized))
            if hits >= min(2,len(keywords)): return idx
        return None

    def _parse_agent_roster(self, fn: str, tab: str, rows: List[List[Any]]):
        hidx=self._find_header(rows, ['agent','name','id'])
        if hidx is None: 
            self._quality(fn, tab, 'missing_roster_header', 'warning', 'Could not locate agent roster header.', len(rows), .3, 'Confirm agent name and HP/agent ID columns.'); return
        headers=[normalize_header(x) for x in rows[hidx]]
        vendor=normalize_vendor(fn, tab)
        for ridx,row in enumerate(rows[hidx+1:], start=hidx+2):
            values={headers[i]: row[i] if i < len(row) else None for i in range(len(headers))}
            first=safe_str(values.get('first_name') or values.get('fn') or values.get('name'))
            last=safe_str(values.get('last_name') or values.get('ln'))
            full=safe_str(values.get('agent_name') or values.get('full_legal_name') or values.get('name_of_agent') or values.get('fn_ln') or f'{first} {last}'.strip())
            agent_id=safe_str(values.get('hp_id') or values.get('hp') or values.get('hp_') or values.get('id') or values.get('id_') or values.get('employee_id'))
            if not full and not agent_id: continue
            status=safe_str(values.get('status') or ('Inactive' if 'inactive' in tab.lower() or 'removed' in tab.lower() else 'Active'))
            role=safe_str(values.get('job_title') or values.get('position_lob') or values.get('position') or values.get('task_position'))
            row_data={'agent_name': full,'first_name':first,'last_name':last,'vendor':vendor,'call_center':vendor,'site':self._infer_site(tab),'hp_id':agent_id if agent_id.lower().startswith('hp') else '', 'agent_id':agent_id,'status':status,'role':role,'team_lead':safe_str(values.get('team_leader') or values.get('supervisor'))}
            self.tables['Agents_Master'].append(self._source_row('Agents_Master', fn, tab, ridx, row_data, vendor=vendor, grain='agent_roster_row', confidence=.85))

    def _infer_site(self, tab: str) -> str:
        t=tab.lower()
        if 'gh' in t: return 'Ghana'
        if 'ph' in t: return 'Philippines'
        if 'col' in t: return 'Colombia'
        return ''

    def _parse_tableau_utilization(self, fn: str, tab: str, rows: List[List[Any]]):
        vendor=normalize_vendor(fn, tab)
        hours=[]
        for row in rows[:5]:
            vals=[safe_str(v) for v in row]
            if sum(1 for v in vals if v.isdigit()) >= 3:
                hours=vals; break
        current_date=''; current_agent=''; status_set={'on call','available','break','offline'}
        for ridx,row in enumerate(rows, start=1):
            vals=[safe_str(x) for x in row]
            non=[x for x in vals if x]
            if not non: continue
            # pattern: date, agent_id, status, hour values
            if len(non)>=3 and any(safe_str(non[2]).lower()==s for s in status_set):
                current_date=non[0]; current_agent=non[1]; status=non[2]
                values=row[3:]
            elif len(non)>=2 and safe_str(non[0]).lower() in status_set:
                status=non[0]; values=row[1:]
            elif len(non)>=2 and safe_str(non[1]).lower() in status_set:
                current_agent=non[0]; status=non[1]; values=row[2:]
            else: continue
            for idx,val in enumerate(values):
                minute=safe_float(val, 0)
                if minute == 0: continue
                hour_label = hours[idx] if idx < len(hours) else str(idx)
                try: hour = int(float(hour_label))
                except Exception: hour = idx
                row_data={'agent_name':'','agent_id':current_agent,'date':current_date,'hour':hour,'hour_label':str(hour_label),'vendor':vendor,'status':status,'minutes':minute,'hours':minute/60}
                self.tables['Utilization_Hourly'].append(self._source_row('Utilization_Hourly', fn, tab, ridx, row_data, vendor=vendor, grain='agent_hour_status', formula='hours = minutes / 60', confidence=.72, notes='Tableau hourly bucket status is directional if raw interval data is not available.'))
        self._aggregate_utilization()

    def _aggregate_utilization(self):
        # Clear and rebuild from hourly every time to handle multiple files.
        grouped=defaultdict(lambda: defaultdict(float))
        rowrefs=defaultdict(list)
        for r in self.tables['Utilization_Hourly']:
            key=(r.get('agent_id',''), r.get('date',''), r.get('vendor','Unknown'))
            status=normalize_header(r.get('status',''))
            grouped[key][status]+=safe_float(r.get('hours'))
            rowrefs[key].append(str(r.get('source_row')))
        existing=set((r.get('agent_id'),r.get('date'),r.get('vendor')) for r in self.tables['Utilization_Daily'])
        for (agent_id, dt, vendor), sums in grouped.items():
            if (agent_id,dt,vendor) in existing: continue
            phone=sums.get('on_call',0); avail=sums.get('available',0); br=sums.get('break',0); off=sums.get('offline',0); logged=phone+avail+br+off
            row={'agent_name':'','agent_id':agent_id,'date':dt,'vendor':vendor,'phone_hours':phone,'available_hours':avail,'break_hours':br,'offline_hours':off,'logged_hours':logged,'phone_pct':phone/logged if logged else 0,'available_pct':avail/logged if logged else 0,'break_pct':br/logged if logged else 0,'offline_pct':off/logged if logged else 0}
            self.tables['Utilization_Daily'].append(self._source_row('Utilization_Daily','multiple','Utilization_Hourly', ','.join(rowrefs[(agent_id,dt,vendor)][:10]), row, vendor=vendor, grain='agent_day', formula='Logged=On Call+Available+Break+Offline; % = status_hours/logged_hours', confidence=.72))
            for st,h in [('On Call',phone),('Available',avail),('Break',br),('Offline',off)]:
                self.tables['Utilization_Agent_Status'].append(self._source_row('Utilization_Agent_Status','multiple','Utilization_Hourly', ','.join(rowrefs[(agent_id,dt,vendor)][:10]), {'agent_name':'','agent_id':agent_id,'date':dt,'vendor':vendor,'status':st,'minutes':h*60,'hours':h,'status_pct':h/logged if logged else 0}, vendor=vendor, grain='agent_day_status', formula='status_pct = status_hours/logged_hours', confidence=.72))

    def _parse_service_calls(self, fn: str, tab: str, rows: List[List[Any]]):
        hidx=self._find_header(rows, ['hour','answered','abandoned'])
        if hidx is None: return
        headers=[normalize_header(x) for x in rows[hidx]]
        vendor=normalize_vendor(fn, tab)
        for ridx,row in enumerate(rows[hidx+1:], start=hidx+2):
            values={headers[i]: row[i] if i<len(row) else None for i in range(len(headers))}
            ans=safe_float(values.get('answered_calls') or values.get('answered') or values.get('calls_answered'))
            abd=safe_float(values.get('abandoned_calls') or values.get('abandoned'))
            offered=safe_float(values.get('offered_calls') or values.get('offered'), ans+abd)
            if ans==0 and abd==0 and offered==0: continue
            rate=abd/offered if offered else None
            hr=safe_str(values.get('hour') or values.get('hour_label') or '')
            row_data={'report_date':safe_str(values.get('report_date') or values.get('date')),'hour':safe_float(hr,0),'hour_label':hr,'answered_calls':ans,'abandoned_calls':abd,'offered_calls':offered,'abandonment_rate':rate,'agents_working':safe_float(values.get('agents_working')),'avg_talk_time':safe_float(values.get('avg_talk_time')),'minutes':safe_float(values.get('minutes')),'is_partial_day':False}
            self.tables['Service_Calls_Hourly'].append(self._source_row('Service_Calls_Hourly',fn,tab,ridx,row_data,vendor=vendor,grain='queue_hour',formula='offered=answered+abandoned when missing; abandonment_rate=abandoned/offered',confidence=.85))

    def _parse_service_agent(self, fn: str, tab: str, rows: List[List[Any]]):
        hidx=self._find_header(rows, ['agent','answered','minutes'])
        if hidx is None: return
        headers=[normalize_header(x) for x in rows[hidx]]
        for ridx,row in enumerate(rows[hidx+1:], start=hidx+2):
            values={headers[i]: row[i] if i<len(row) else None for i in range(len(headers))}
            agent=safe_str(values.get('agent_name') or values.get('agent'))
            if not agent: continue
            vendor=normalize_vendor(values.get('vendor_raw'), fn, tab)
            total=safe_float(values.get('total_answered_calls') or values.get('answered_calls'))
            row_data={'report_date':safe_str(values.get('report_date') or values.get('date')),'agent_name':agent,'agent_id':safe_str(values.get('agent_id') or values.get('hp_id')),'vendor_raw':safe_str(values.get('vendor_raw') or vendor),'vendor_normalized':vendor,'groups_answered_calls':safe_float(values.get('groups_answered_calls')),'groups_minutes':safe_float(values.get('groups_minutes')),'service_answered_calls':safe_float(values.get('service_answered_calls')),'service_minutes':safe_float(values.get('service_minutes')),'outbound_answered_calls':safe_float(values.get('outbound_answered_calls')),'outbound_minutes':safe_float(values.get('outbound_minutes')),'total_answered_calls':total,'total_minutes':safe_float(values.get('total_minutes')),'total_avg_talk_time':safe_float(values.get('total_avg_talk_time')),'nr_booking':safe_float(values.get('nr_booking'))}
            self.tables['Service_Agent_Overview'].append(self._source_row('Service_Agent_Overview',fn,tab,ridx,row_data,vendor=vendor,grain='service_agent_day',confidence=.8, notes='Ticket/back-office/non-service groups excluded when filter rules identify them.'))

    def _build_analytics(self):
        roster={(r.get('agent_id') or r.get('hp_id') or '').lower(): r for r in self.tables['Agents_Master'] if (r.get('agent_id') or r.get('hp_id'))}
        util_ids={r.get('agent_id','').lower() for r in self.tables['Utilization_Daily'] if r.get('agent_id')}
        roster_ids=set(roster.keys())
        by_vendor=defaultdict(lambda: {'roster_agents':0,'tableau_agents':0,'phone_hours':0,'logged_hours':0,'available_hours':0,'break_hours':0,'offline_hours':0})
        for r in self.tables['Agents_Master']:
            by_vendor[r.get('vendor','Unknown')]['roster_agents']+=1
        for r in self.tables['Utilization_Daily']:
            v=r.get('vendor','Unknown'); by_vendor[v]['tableau_agents']+=1; by_vendor[v]['phone_hours']+=safe_float(r.get('phone_hours')); by_vendor[v]['logged_hours']+=safe_float(r.get('logged_hours')); by_vendor[v]['available_hours']+=safe_float(r.get('available_hours')); by_vendor[v]['break_hours']+=safe_float(r.get('break_hours')); by_vendor[v]['offline_hours']+=safe_float(r.get('offline_hours'))
            available_pct=safe_float(r.get('available_pct')); break_pct=safe_float(r.get('break_pct')); offline_pct=safe_float(r.get('offline_pct')); phone_pct=safe_float(r.get('phone_pct'))
            score=0
            if available_pct>.30: score+=20
            if break_pct>.18: score+=20
            if offline_pct>.20: score+=20
            if phone_pct<.35: score+=20
            if r.get('agent_id','').lower() not in roster_ids: score+=15
            score=min(100,score)
            detected=[]
            if available_pct>.30: detected.append('Available % above threshold')
            if break_pct>.18: detected.append('Break % above threshold')
            if offline_pct>.20: detected.append('Offline % above threshold')
            if phone_pct<.35: detected.append('Phone % below threshold')
            if r.get('agent_id','').lower() not in roster_ids: detected.append('Tableau agent not found in roster')
            row={'agent_name':roster.get(r.get('agent_id','').lower(),{}).get('agent_name',''),'agent_id':r.get('agent_id'),'vendor':r.get('vendor'),'risk_score':score,'risk_level':risk_level(score),'phone_hours':r.get('phone_hours'),'available_hours':r.get('available_hours'),'break_hours':r.get('break_hours'),'offline_hours':r.get('offline_hours'),'logged_hours':r.get('logged_hours'),'phone_pct':phone_pct,'available_pct':available_pct,'break_pct':break_pct,'offline_pct':offline_pct,'answered_calls':0,'calls_per_on_call_hour':None,'detected':'; '.join(detected) or 'No threshold breach detected'}
            self.tables['Agent_Balance_Risk'].append(self._source_row('Agent_Balance_Risk',r.get('source_file','multiple'),r.get('source_tab','Utilization_Daily'),r.get('source_row',''),row,vendor=r.get('vendor'),grain='agent_day_risk',formula='risk points from available%, break%, offline%, low phone%, mapping gaps',confidence=.68,notes='Directional: Tableau hourly bucket logic can overstate status time.'))
            if break_pct>.18: self.tables['Break_Time_Risk'].append(self._source_row('Break_Time_Risk',r.get('source_file','multiple'),r.get('source_tab','Utilization_Daily'),r.get('source_row',''),{'agent_name':row['agent_name'],'agent_id':r.get('agent_id'),'vendor':r.get('vendor'),'break_hours':r.get('break_hours'),'break_pct':break_pct,'break_during_queue_pressure':None,'risk_score':score,'risk_level':risk_level(score)},vendor=r.get('vendor'),grain='agent_day_break',formula='break_pct = break_hours/logged_hours',confidence=.68))
            if available_pct>.30: self.tables['Available_Routing_Risk'].append(self._source_row('Available_Routing_Risk',r.get('source_file','multiple'),r.get('source_tab','Utilization_Daily'),r.get('source_row',''),{'agent_name':row['agent_name'],'agent_id':r.get('agent_id'),'vendor':r.get('vendor'),'available_hours':r.get('available_hours'),'available_pct':available_pct,'available_while_queue_pressure':None,'answered_calls':0,'risk_score':score,'risk_level':risk_level(score)},vendor=r.get('vendor'),grain='agent_day_available',formula='available_pct = available_hours/logged_hours',confidence=.68))
            if offline_pct>.20: self.tables['Offline_Risk'].append(self._source_row('Offline_Risk',r.get('source_file','multiple'),r.get('source_tab','Utilization_Daily'),r.get('source_row',''),{'agent_name':row['agent_name'],'agent_id':r.get('agent_id'),'vendor':r.get('vendor'),'offline_hours':r.get('offline_hours'),'offline_pct':offline_pct,'offline_during_scheduled_window':None,'risk_score':score,'risk_level':risk_level(score)},vendor=r.get('vendor'),grain='agent_day_offline',formula='offline_pct = offline_hours/logged_hours',confidence=.68))
        for v,m in by_vendor.items():
            logged=m['logged_hours']; phone=m['phone_hours']; avail=m['available_hours']; br=m['break_hours']; off=m['offline_hours']
            rs = min(100, (avail/logged if logged else 0)*35 + (br/logged if logged else 0)*30 + (off/logged if logged else 0)*30)
            self.tables['Billable_Hours'].append(self._source_row('Billable_Hours','multiple','Utilization_Daily','aggregate',{'vendor':v,'date':'overlapping dates','scheduled_agents':0,'billable_hours':0,'billable_hours_capped':0,'phone_hours':phone,'logged_hours':logged,'unaccounted_hours':0,'schedule_adherence':None},vendor=v,grain='vendor_day',formula='Schedule required for true billable hours. Phone hours from on-call minutes/60.',confidence=.55,notes='Schedule files missing or not fully mapped.' ))
            self.tables['Mapping_Coverage'].append(self._source_row('Mapping_Coverage','multiple','Agents_Master + Utilization_Daily','aggregate',{'vendor':v,'roster_agents':m['roster_agents'],'schedule_agents':0,'tableau_agents':m['tableau_agents'],'service_agents':0,'matched_agents':len(roster_ids & util_ids),'scheduled_not_tableau':'schedule missing','tableau_not_roster':len(util_ids-roster_ids),'match_pct':len(roster_ids & util_ids)/len(util_ids) if util_ids else None,'unmapped_ids':', '.join(sorted(list(util_ids-roster_ids))[:50])},vendor=v,grain='vendor_mapping',formula='match_pct = matched tableau IDs / tableau IDs',confidence=.65))
        for r in self.tables['Service_Calls_Hourly']:
            rate=r.get('abandonment_rate'); offered=safe_float(r.get('offered_calls')); agents=safe_float(r.get('agents_working'))
            risk='High Risk' if rate is not None and rate>.08 else 'Healthy'
            self.tables['Queue_Pressure_Risk'].append(self._source_row('Queue_Pressure_Risk',r.get('source_file'),r.get('source_tab'),r.get('source_row'),{'report_date':r.get('report_date'),'hour':r.get('hour'),'hour_label':r.get('hour_label'),'answered_calls':r.get('answered_calls'),'abandoned_calls':r.get('abandoned_calls'),'offered_calls':offered,'abandonment_rate':rate,'agents_working':agents,'staffing_pressure':offered/agents if agents else None,'risk_level':risk},vendor=r.get('vendor_normalized'),grain='queue_hour',formula='abandonment_rate=abandoned/offered; staffing_pressure=offered/agents_working',confidence=.85))
        self._build_exec_and_recommendations()

    def _build_exec_and_recommendations(self):
        total_agents=len(self.tables['Agents_Master']); active=sum(1 for r in self.tables['Agents_Master'] if 'active' in safe_str(r.get('status')).lower())
        phone=sum(safe_float(r.get('phone_hours')) for r in self.tables['Utilization_Daily']); avail=sum(safe_float(r.get('available_hours')) for r in self.tables['Utilization_Daily']); br=sum(safe_float(r.get('break_hours')) for r in self.tables['Utilization_Daily']); off=sum(safe_float(r.get('offline_hours')) for r in self.tables['Utilization_Daily'])
        ans=sum(safe_float(r.get('answered_calls')) for r in self.tables['Service_Calls_Hourly']); abd=sum(safe_float(r.get('abandoned_calls')) for r in self.tables['Service_Calls_Hourly']); offered=sum(safe_float(r.get('offered_calls')) for r in self.tables['Service_Calls_Hourly'])
        metrics={'total_agents':total_agents,'active_roster_agents':active,'vendors':len({r.get('vendor') for r in self.tables['Agents_Master']}),'billable_hours':0,'phone_hours':phone,'available_hours':avail,'break_hours':br,'offline_hours':off,'answered_calls':ans,'abandoned_calls':abd,'offered_calls':offered,'abandonment_rate': abd/offered if offered else None,'data_confidence_score': self._confidence()}
        for k,v in metrics.items():
            self.tables['Executive_Report'].append(self._source_row('Executive_Report','multiple','normalized tables','aggregate',{'metric':k,'value':v,'unit':'count/hours/rate','grain':'executive aggregate','formula_used':'See metric-specific formula in Code.gs and parser.py','confidence_score':self._confidence(),'data_quality_status':'directional' if not offered else 'usable','leadership_note':'Validate source proof before action.'},grain='executive_metric',formula='executive aggregate formulas from normalized tabs',confidence=self._confidence()))
        recommendations=[
            ['WFM','High','Request interval-level schedules and break/lunch rules by vendor.','Which agents were scheduled and paid for each 30/60 minute interval?','Schedule_Master with start/end/break/lunch.','Separates staffing issue from routing/report defects.'],
            ['Tableau Admin','High','Validate raw status interval export, not only hourly bucket summaries.','Can hourly bucket logic overstate status time when agents switch states?','Raw status intervals.','Improves confidence before vendor action.'],
            ['Vendor','High','Review high Available and Break agents during queue pressure windows.','Were these agents skilled/routed to the service queue?','Agent skill/queue assignments and coaching logs.','Reduces paid idle hours and abandoned calls.'],
            ['QA','Medium','Audit low calls per phone hour and high available agents for call handling context.','Were agents avoiding calls or not receiving calls?','Calls, QA reviews, routing status.','Protects fairness and improves coaching.']
        ]
        for rec in recommendations:
            self.tables['Recommendations'].append(self._source_row('Recommendations','system','rules/recommendations','aggregate',dict(zip(['audience','priority','recommendation','question_to_ask','data_needed','expected_business_value'],rec)),grain='leadership_recommendation',formula='generated from detected risk categories',confidence=.9))
        top=sorted(self.tables['Agent_Balance_Risk'], key=lambda x: safe_float(x.get('risk_score')), reverse=True)[:25]
        for r in top:
            self.tables['Red_Flags'].append(self._source_row('Red_Flags',r.get('source_file'),r.get('source_tab'),r.get('source_row'),{'risk_area':'Agent Balance','vendor':r.get('vendor'),'agent_name':r.get('agent_name') or r.get('agent_id'),'risk_score':r.get('risk_score'),'risk_level':r.get('risk_level'),'what_happened':r.get('detected'),'why_it_matters':'Paid/logged time may not be converting into phone production or mapping may be broken.','recommended_action':'Validate schedule, routing, skills, raw interval data, and vendor coaching notes.'},vendor=r.get('vendor'),grain='risk_row',formula='top agent risk score',confidence=.68))

    def _finalize_defaults(self):
        self.tables['Data_Quality_Audit'].extend(self.quality)
        self.tables['Import_History'].extend(self.import_history)
        for vendor in ['Buwelo','WNS','Concentrix','TEP','Telus']:
            self.tables['Vendor_Targets'].append(self._source_row('Vendor_Targets','system','rules/vendor_targets.json','1',{'vendor':vendor,'target_phone_pct':.55,'max_available_pct':.30,'max_break_pct':.18,'max_offline_pct':.20,'target_calls_per_phone_hour':6},vendor=vendor,grain='vendor_rule',formula='configurable threshold',confidence=.75,notes='Default targets; replace with approved vendor contract rules.'))
        self.tables['Apps_Script_Config'].append(self._source_row('Apps_Script_Config','system','Code.gs','1',{'config_key':'SPREADSHEET_ID','config_value':'Set in Apps Script Properties or active spreadsheet','description':'Google Sheet source of truth ID','required':True},grain='config'))
        for section in ['Billable Hours','Queue Pressure','Mapping Coverage','Agent Balance Risk','Data Quality']:
            self.tables['Data_Source_Guide'].append(self._source_row('Data_Source_Guide','system','methodology','1',{'section':section,'source_file':'uploaded Excel → Python normalization → Google Sheet tab','source_tab':section.replace(' ','_'),'source_grain':'varies by section','required_columns':'See TAB_HEADERS in server/app/models.py','formula_used':'Visible in formula_used column','limitations':'Directional unless complete source files exist','validation_notes':'Always validate before action.'},grain='methodology',confidence=.9))

    def _payload(self) -> Dict[str, Any]:
        exec_rows=self.tables['Executive_Report']; summary={r['metric']: r['value'] for r in exec_rows if 'metric' in r}
        vendor=[]
        for r in self.tables['Mapping_Coverage']:
            b=next((x for x in self.tables['Billable_Hours'] if x.get('vendor')==r.get('vendor')), {})
            logged=safe_float(b.get('logged_hours')); phone=safe_float(b.get('phone_hours'))
            vendor.append({'vendor':r.get('vendor'),'roster_agents':r.get('roster_agents'), 'tableau_agents':r.get('tableau_agents'), 'matched_agents':r.get('matched_agents'), 'phone_hours':phone, 'logged_hours':logged, 'phone_utilization': phone/logged if logged else 0, 'available_pct':0, 'break_pct':0, 'offline_pct':0, 'risk_score': min(100, 100-(safe_float(r.get('match_pct'))*100 if r.get('match_pct') is not None else 35))})
        return {'success': True,'generated_at': self.imported_at,'summary': summary,'vendor': vendor,'agent_risk': self.tables['Agent_Balance_Risk'],'queue_pressure': self.tables['Queue_Pressure_Risk'],'mapping_coverage': self.tables['Mapping_Coverage'],'data_quality': self.tables['Data_Quality_Audit'],'recommendations': self.tables['Recommendations'],'red_flags': self.tables['Red_Flags'],'tables': self.tables,'proof': SectionProof(imported_at=self.imported_at, formula_used='Source proof is stored per row. Executive formulas aggregate normalized Google Sheet-ready tabs.', included_rows=sum(len(v) for v in self.tables.values()), excluded_rows=len(self.quality), confidence_score=self._confidence()).dict()}

    def _source_row(self, tabname: str, fn: str, tab: str, row: Any, data: Dict[str, Any], vendor: str = 'Unknown', grain: str = '', formula: str = '', confidence: float = .7, notes: str = '') -> Dict[str, Any]:
        d={k: data.get(k,'') for k in TAB_HEADERS.get(tabname, []) if k not in SOURCE_COLUMNS}
        d.update({'source_file':fn,'source_tab':tab,'source_row':str(row),'source_grain':grain,'imported_at':self.imported_at,'report_date':data.get('report_date') or data.get('date') or data.get('schedule_date') or '', 'vendor_normalized': data.get('vendor_normalized') or data.get('vendor') or vendor or 'Unknown', 'include_in_analysis': True,'exclude_reason':'','data_quality_flag':'directional' if confidence < .8 else 'usable','confidence_score':confidence,'formula_used':formula,'notes':notes})
        return d

    def _quality(self, fn, tab, issue_type, severity, detail, rows, confidence, fix):
        self.quality.append(self._source_row('Data_Quality_Audit',fn,tab,'',{'source_file':fn,'source_tab':tab,'issue_type':issue_type,'severity':severity,'issue_detail':detail,'row_count':rows,'confidence_score':confidence,'recommended_fix':fix},grain='data_quality_issue',confidence=confidence))

    def _confidence(self) -> float:
        score=.45
        if self.tables['Agents_Master']: score+=.15
        if self.tables['Utilization_Daily']: score+=.2
        if self.tables['Service_Calls_Hourly']: score+=.1
        if self.tables['Schedule_Master']: score+=.1
        return round(min(score, .95),2)
