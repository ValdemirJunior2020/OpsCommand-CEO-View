# server/app/models.py
from __future__ import annotations
from dataclasses import dataclass, asdict
from datetime import datetime
from typing import Any, Dict, List

SOURCE_COLUMNS = [
    'source_file','source_tab','source_row','source_grain','imported_at','report_date',
    'vendor_normalized','include_in_analysis','exclude_reason','data_quality_flag',
    'confidence_score','formula_used','notes'
]

GOOGLE_SHEET_TABS = [
    'Agents_Master','Utilization_Daily','Utilization_Hourly','Utilization_Agent_Status',
    'Service_Calls_Hourly','Service_Calls_Daily','Service_Agent_Overview','Service_Queue_Summary',
    'Schedule_Master','Schedule_Daily','Billable_Hours','Mapping_Coverage','Agent_Balance_Risk',
    'Queue_Pressure_Risk','Break_Time_Risk','Available_Routing_Risk','Offline_Risk','Vendor_Targets',
    'Vendor_Filter_Rules','Data_Source_Guide','Data_Quality_Audit','Import_History','Executive_Report',
    'Red_Flags','Recommendations','Apps_Script_Config'
]

TAB_HEADERS: Dict[str, List[str]] = {
    'Agents_Master': ['agent_name','first_name','last_name','vendor','call_center','site','hp_id','agent_id','status','role','team_lead'] + SOURCE_COLUMNS,
    'Utilization_Daily': ['agent_name','agent_id','date','vendor','phone_hours','available_hours','break_hours','offline_hours','logged_hours','phone_pct','available_pct','break_pct','offline_pct'] + SOURCE_COLUMNS,
    'Utilization_Hourly': ['agent_name','agent_id','date','hour','hour_label','vendor','status','minutes','hours'] + SOURCE_COLUMNS,
    'Utilization_Agent_Status': ['agent_name','agent_id','date','vendor','status','minutes','hours','status_pct'] + SOURCE_COLUMNS,
    'Service_Calls_Hourly': ['report_date','hour','hour_label','answered_calls','abandoned_calls','offered_calls','abandonment_rate','agents_working','avg_talk_time','minutes','is_partial_day'] + SOURCE_COLUMNS,
    'Service_Calls_Daily': ['report_date','answered_calls','abandoned_calls','offered_calls','abandonment_rate','agents_working','avg_talk_time','minutes'] + SOURCE_COLUMNS,
    'Service_Agent_Overview': ['report_date','agent_name','agent_id','vendor_raw','vendor_normalized','groups_answered_calls','groups_minutes','service_answered_calls','service_minutes','outbound_answered_calls','outbound_minutes','total_answered_calls','total_minutes','total_avg_talk_time','nr_booking'] + SOURCE_COLUMNS,
    'Service_Queue_Summary': ['report_date','queue','answered_calls','abandoned_calls','offered_calls','abandonment_rate','avg_talk_time','risk_signal'] + SOURCE_COLUMNS,
    'Schedule_Master': ['agent_name','agent_id','vendor','schedule_date','start_time','end_time','paid_hours','break_time','lunch_time','full_time_part_time','site','schedule_notes'] + SOURCE_COLUMNS,
    'Schedule_Daily': ['agent_name','agent_id','vendor','schedule_date','paid_hours','paid_hours_capped','break_time','lunch_time','schedule_coverage'] + SOURCE_COLUMNS,
    'Billable_Hours': ['vendor','date','scheduled_agents','billable_hours','billable_hours_capped','phone_hours','logged_hours','unaccounted_hours','schedule_adherence'] + SOURCE_COLUMNS,
    'Mapping_Coverage': ['vendor','roster_agents','schedule_agents','tableau_agents','service_agents','matched_agents','scheduled_not_tableau','tableau_not_roster','match_pct','unmapped_ids'] + SOURCE_COLUMNS,
    'Agent_Balance_Risk': ['agent_name','agent_id','vendor','risk_score','risk_level','phone_hours','available_hours','break_hours','offline_hours','logged_hours','phone_pct','available_pct','break_pct','offline_pct','answered_calls','calls_per_on_call_hour','detected'] + SOURCE_COLUMNS,
    'Queue_Pressure_Risk': ['report_date','hour','hour_label','answered_calls','abandoned_calls','offered_calls','abandonment_rate','agents_working','staffing_pressure','risk_level'] + SOURCE_COLUMNS,
    'Break_Time_Risk': ['agent_name','agent_id','vendor','break_hours','break_pct','break_during_queue_pressure','risk_score','risk_level'] + SOURCE_COLUMNS,
    'Available_Routing_Risk': ['agent_name','agent_id','vendor','available_hours','available_pct','available_while_queue_pressure','answered_calls','risk_score','risk_level'] + SOURCE_COLUMNS,
    'Offline_Risk': ['agent_name','agent_id','vendor','offline_hours','offline_pct','offline_during_scheduled_window','risk_score','risk_level'] + SOURCE_COLUMNS,
    'Vendor_Targets': ['vendor','target_phone_pct','max_available_pct','max_break_pct','max_offline_pct','target_calls_per_phone_hour'] + SOURCE_COLUMNS,
    'Vendor_Filter_Rules': ['vendor_raw','vendor_normalized','group_name','include_in_service_analysis','exclude_reason','rule_notes'] + SOURCE_COLUMNS,
    'Data_Source_Guide': ['section','source_file','source_tab','source_grain','required_columns','formula_used','limitations','validation_notes'] + SOURCE_COLUMNS,
    'Data_Quality_Audit': ['source_file','source_tab','issue_type','severity','issue_detail','row_count','confidence_score','recommended_fix'] + SOURCE_COLUMNS,
    'Import_History': ['imported_at','source_file','tabs_read','rows_read','report_type','confidence_score','status','notes'] + SOURCE_COLUMNS,
    'Executive_Report': ['metric','value','unit','grain','formula_used','confidence_score','data_quality_status','leadership_note'] + SOURCE_COLUMNS,
    'Red_Flags': ['risk_area','vendor','agent_name','risk_score','risk_level','what_happened','why_it_matters','recommended_action'] + SOURCE_COLUMNS,
    'Recommendations': ['audience','priority','recommendation','question_to_ask','data_needed','expected_business_value'] + SOURCE_COLUMNS,
    'Apps_Script_Config': ['config_key','config_value','description','required'] + SOURCE_COLUMNS,
}

@dataclass
class SectionProof:
    source_file: str = 'Python processed JSON / Google Sheet API'
    source_tab: str = 'Executive_Report'
    source_row: str = 'calculated aggregate'
    source_grain: str = 'mixed'
    report_date: str = ''
    imported_at: str = ''
    formula_used: str = ''
    included_rows: int = 0
    excluded_rows: int = 0
    data_quality_status: str = 'directional'
    confidence_score: float = 0.7
    validation_notes: str = 'Validate schedules, vendor rules, routing/skills, and raw interval-level data before final action.'

    def dict(self) -> Dict[str, Any]:
        return asdict(self)
