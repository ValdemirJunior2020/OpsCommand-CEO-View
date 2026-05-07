# Analyzed Excel Findings Before Coding

I inspected the uploaded ZIP first. It contains 9 Excel files:

- `Telus Utilization (1).xlsx`
- `Buwelo Service (2).xlsx`
- `Concentrix Service (2).xlsx`
- `WNS Service (2).xlsx`
- `Buwelo Agents .xlsx`
- `WNS Agents.xlsx`
- `Concentrix Logins.xlsx`
- `concentrix_agent_names_hp_ids.xlsx`
- `concentrix_agent_names_hp_ids (1).xlsx`

## What the files show

### Tableau / service utilization exports
The Service/Telus files are not normal flat tables. They use a pivot-like layout:

- row 1 starts with `summary_date`
- row 2 contains hour buckets such as `5, 6, 7, 8...`
- the data repeats by date + HP ID + status
- statuses include `Break`, `On Call`, `Available`, and `Offline`
- values appear to be minutes by hour bucket
- `Grand Total` rows/columns may exist

The backend parser therefore reads every used cell and reconstructs normalized rows into:

- `Utilization_Hourly`
- `Utilization_Daily`
- `Utilization_Agent_Status`
- `Agent_Balance_Risk`
- `Break_Time_Risk`
- `Available_Routing_Risk`
- `Offline_Risk`

Important limitation: Tableau hourly bucket status data is marked directional unless raw interval-level status data exists.

### Agent roster files
The roster files have useful agent mapping data but headers are not always on row 1.

Examples detected:

- Concentrix: `Employee ID`, `Full Legal Name`, `Team Leader`, `Status`, `HP ID`
- WNS: `First Name`, `Last Name`, `Supervisor`, `Email`, `ID*`, `Billable Hour Yes/No`
- Buwelo: multiple active-agent tabs by site, plus removed/inactive tabs

The backend detects headers even when they are lower in the sheet and normalizes into `Agents_Master`.

### Missing for full CEO-grade truth
The uploaded ZIP does not include a complete schedule file or service call queue file with answered + abandoned + offered calls. Because of that:

- true billable hours cannot be finalized yet
- schedule adherence cannot be finalized yet
- abandonment rate cannot be trusted unless answered/offered calls are uploaded
- available-while-abandoned risk is prepared but needs queue data by date/hour

The dashboard will clearly show these as data quality limitations instead of hallucinating conclusions.
