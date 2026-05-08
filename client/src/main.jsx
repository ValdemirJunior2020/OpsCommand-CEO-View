// /client/src/main.jsx
import React, { useEffect, useMemo, useState } from 'react'
import { createRoot } from 'react-dom/client'
import {
  Activity,
  AlertTriangle,
  Bot,
  BrainCircuit,
  BriefcaseBusiness,
  CalendarClock,
  CheckCircle2,
  ClipboardList,
  Database,
  FileSpreadsheet,
  Gauge,
  HelpCircle,
  Layers3,
  LineChart,
  Network,
  PhoneCall,
  RefreshCcw,
  ShieldAlert,
  TimerReset,
  Upload,
  Users,
  X,
} from 'lucide-react'
import {
  Bar,
  BarChart,
  CartesianGrid,
  Line,
  LineChart as RLineChart,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from 'recharts'
import './styles.css'

const API_BASE =
  import.meta.env.VITE_API_BASE_URL ||
  import.meta.env.VITE_API_BASE ||
  'http://localhost:8000'

const APPS_SCRIPT_URL =
  import.meta.env.VITE_GOOGLE_SHEET_API_URL ||
  import.meta.env.VITE_APPS_SCRIPT_URL ||
  ''

const GOOGLE_SHEET_URL =
  'https://docs.google.com/spreadsheets/d/1Uy-G9Xw4IWfC5KSMIrs4eU5wPHSjzMSYhNUeAtXD7oI/edit?gid=1260461975#gid=1260461975'

const LOADING_GIF_URL =
  'https://media1.tenor.com/m/NxdqTS524pYAAAAC/go-birds.gif'

const LOADING_MESSAGES = [
  'Reading Jim’s utilization view… Go Birds! 🦅',
  'Checking Available time… making sure nobody is running prevent defense. 🏈',
  'Reviewing On Break time… challenge flag ready if needed. 🚩',
  'Loading On Call, Offline, and Outbound data… moving the chains. 🔥',
  'Checking queue pressure… no abandoned-call trick plays allowed. 📞',
  'Reading the opscommand Google Sheet… Eagles offense is warming up. 🦅📊',
  'Looking for break-time abuse… the referee is watching. 👀🚩',
  'Building the CEO view… touchdown drive in progress. 🏆',
  'Checking vendor performance… every yard matters. 💪',
  'Validating data quality… false starts will be flagged. 🧾🚩',
  'Protecting leadership from bad data… strong defense wins games. 🛡️🦅',
  'Preparing Jim’s dashboard… Philly energy loading. 💚🦅',
]

const COLORS = {
  yellow: '#fde68a',
  yellowStrong: '#facc15',
  orange: '#f59e0b',
  blue: '#93c5fd',
  cyan: '#67e8f9',
  pink: '#fb7185',
  green: '#86efac',
  white: '#f8fbff',
  grid: 'rgba(255,255,255,0.18)',
}

const sections = [
  ['CEO Executive Summary', 'Leadership-ready operational utilization view.', BriefcaseBusiness, 'NEW'],
  ['Vendor Command Center', 'Compare vendor utilization, production, and risk.', Users, ''],
  ['Jim Utilization Scope', 'Available, On Break, On Call, Logged Out, and Outbound.', CalendarClock, 'NEW'],
  ['Agent Balance & Queue Risk', 'Find idle, break, offline, and utilization risk.', Gauge, 'NEW'],
  ['Queue Pressure Intelligence', 'Answered, abandoned, and offered call visibility.', PhoneCall, 'NEW'],
  ['Abandonment + Offered Calls', 'Abandonment rate requires offered calls, never abandoned alone.', LineChart, ''],
  ['Mapping Coverage', 'Roster, Tableau, and production matching.', Network, 'NEW'],
  ['Agent Drilldown', 'Agent-level proof and coaching signals.', Activity, ''],
  ['Outbound Phone Time', 'Review outbound calls, outbound minutes, and outbound phone time.', TimerReset, 'NEW'],
  ['AUX / Break / Available / Offline', 'Status mix from utilization reporting.', Layers3, ''],
  ['Break Time Risk', 'Review possible On Break abuse patterns.', AlertTriangle, ''],
  ['Available But Not Getting Calls', 'Available time reviewed with business context.', ShieldAlert, 'NEW'],
  ['Logged Out / Offline Review', 'Offline/logged-out behavior review.', Bot, ''],
  ['Routing / Skill Assignment Risk', 'Possible routing/skill issue when availability stays high.', BrainCircuit, ''],
  ['Data Quality & Trust Score', 'Confidence, missing data, and validation notes.', CheckCircle2, ''],
  ['Google Sheet Sync Center', 'Google Sheet operational data source.', FileSpreadsheet, 'NEW'],
  ['Leadership Recommendations', 'What to ask WFM, vendors, Tableau, QA, and operations.', ClipboardList, ''],
  ['Raw Data Explorer', 'Review normalized rows with source proof.', Database, ''],
  ['Export Center', 'Download Excel, PDF, template, Code.gs, and CSVs.', Upload, ''],
]

const pageConfig = {
  'CEO Executive Summary': {
    tab: 'Executive_Report',
    title: 'CEO Executive Summary',
    subtitle: 'Leadership-ready snapshot of utilization, break risk, outbound work, and vendor behavior.',
    primary:
      'This page gives leadership the high-level view: total agents, phone hours, outbound phone time, break risk, and vendor utilization.',
    action: 'Use this page to quickly identify where leadership should focus first.',
  },
  'Vendor Command Center': {
    tab: 'Vendor_Summary',
    title: 'Vendor Command Center',
    subtitle: 'Compare vendors side by side for utilization behavior and break patterns.',
    primary:
      'This page compares Buwelo, WNS, Concentrix, TEP, and Telus using the utilization data in the Google Sheet.',
    action: 'Use this page to ask vendors why break, offline, or available time is high.',
  },
  'Jim Utilization Scope': {
    tab: 'Agent_Utilization_Summary',
    title: 'Jim Utilization Scope',
    subtitle: 'The exact scope Jim asked for: Available, On Break, On Call, Logged Out, and Outbound.',
    primary:
      'This page keeps the project focused on agent utilization instead of overcomplicating the first version with billing validation.',
    action: 'Use this page to review whether agents are spending too much time On Break.',
  },
  'Agent Balance & Queue Risk': {
    tab: 'Agent_Utilization_Summary',
    title: 'Agent Balance & Queue Risk',
    subtitle: 'Agent-level utilization behavior and coaching signals.',
    primary:
      'This page identifies agents with high break time, low phone time, high offline time, or unusual available time.',
    action: 'Use this as a coaching and validation signal, not a final disciplinary conclusion.',
  },
  'Queue Pressure Intelligence': {
    tab: 'Service_Calls_Hourly',
    title: 'Queue Pressure Intelligence',
    subtitle: 'Hourly queue visibility using answered, abandoned, and offered calls.',
    primary:
      'This page helps determine if queue pressure exists while agents are available, on break, or offline.',
    action:
      'Never use abandoned calls alone. Offered calls are required for decision-grade abandonment rate.',
  },
  'Abandonment + Offered Calls': {
    tab: 'Service_Calls_Hourly',
    title: 'Abandonment + Offered Calls',
    subtitle: 'Abandonment rate must use offered calls, not abandoned calls alone.',
    primary: 'This page protects leadership from misleading abandonment reporting.',
    action: 'Validate Answered + Abandoned + Offered before making decisions.',
  },
  'Mapping Coverage': {
    tab: 'Mapping_Coverage',
    title: 'Mapping Coverage',
    subtitle: 'Roster, Tableau, and production matching.',
    primary:
      'This page shows whether agents in Tableau are mapped to the master roster and production data.',
    action: 'Use this page to find missing IDs, unmapped agents, duplicate IDs, and roster gaps.',
  },
  'Agent Drilldown': {
    tab: 'Agent_Utilization_Summary',
    title: 'Agent Drilldown',
    subtitle: 'Agent-level review with Google Sheet source proof.',
    primary: 'This page is for reviewing one agent at a time using the source data.',
    action: 'Use the Explain button to review why an agent was flagged.',
  },
  'Outbound Phone Time': {
    tab: 'Outbound_Calls',
    title: 'Outbound Phone Time',
    subtitle: 'Outbound calls, outbound minutes, outbound phone hours, and NR booking.',
    primary:
      'This page gives credit for outbound phone work so agents are not judged only by inbound phone time.',
    action:
      'Use this page when an agent has low inbound phone time but may have outbound activity.',
  },
  'AUX / Break / Available / Offline': {
    tab: 'Agent_Utilization_Summary',
    title: 'AUX / Break / Available / Offline',
    subtitle: 'Status mix from utilization reporting.',
    primary:
      'This page shows how logged time is split between On Call, Available, Break, Offline, and AUX/status behavior.',
    action: 'Use this page to understand the status mix before blaming an agent.',
  },
  'Break Time Risk': {
    tab: 'Break_Risk_Review',
    title: 'Break Time Risk',
    subtitle: 'Main abuse review signal requested by Jim.',
    primary: 'This page focuses on agents with high On Break time or high Break percentage.',
    action: 'Validate lunch, coaching, meetings, training, and approved exceptions before action.',
  },
  'Available But Not Getting Calls': {
    tab: 'Agent_Utilization_Summary',
    title: 'Available But Not Getting Calls',
    subtitle: 'Available time reviewed with business context.',
    primary:
      'This page shows agents with high Available time. High Available is not automatically bad, especially overnight.',
    action: 'Review call volume, time of day, routing, skill assignment, and queue setup.',
  },
  'Logged Out / Offline Review': {
    tab: 'Agent_Utilization_Summary',
    title: 'Logged Out / Offline Review',
    subtitle: 'Offline or logged-out time review.',
    primary:
      'This page shows Offline or Logged Out behavior from utilization reporting. It does not prove schedule abuse unless schedule/billable-hours data is provided.',
    action: 'Validate schedule, system issues, vendor notes, and approved exceptions before action.',
  },
  'Routing / Skill Assignment Risk': {
    tab: 'Agent_Utilization_Summary',
    title: 'Routing / Skill Assignment Risk',
    subtitle: 'Possible routing issue when agents are Available but not getting calls.',
    primary:
      'This page helps identify if agents were available but may not have been assigned to the right queue or skill.',
    action: 'Ask Tableau/admin or WFM to validate routing and skill assignment.',
  },
  'Data Quality & Trust Score': {
    tab: 'Data_Quality_Audit',
    title: 'Data Quality & Trust Score',
    subtitle: 'Confidence, missing data, bad headers, and validation blockers.',
    primary: 'This page shows whether the uploaded data is complete enough for leadership review.',
    action: 'Fix missing IDs, missing tabs, bad dates, empty rows, and unmatched agents.',
  },
  'Google Sheet Sync Center': {
    tab: 'Apps_Script_Config',
    title: 'Google Sheet Sync Center',
    subtitle: 'Google Sheet connection, tabs, endpoints, and exports.',
    primary: 'This page confirms the dashboard is connected to the opscommand Google Sheet.',
    action: 'Use this page to test the Apps Script endpoint and open the source sheet.',
  },
  'Leadership Recommendations': {
    tab: 'Recommendations',
    title: 'Leadership Recommendations',
    subtitle: 'What to ask WFM, vendors, Tableau/admin, QA, and operations.',
    primary:
      'This page translates utilization findings into leadership questions and recommended actions.',
    action: 'Use this page for meeting notes and vendor follow-ups.',
  },
  'Raw Data Explorer': {
    tab: 'Agent_Utilization_Summary',
    title: 'Raw Data Explorer',
    subtitle: 'Review normalized rows with source proof.',
    primary: 'This page lets you review the underlying rows feeding the dashboard.',
    action: 'Use this page to validate source rows before presenting findings.',
  },
  'Export Center': {
    tab: 'Import_History',
    title: 'Export Center',
    subtitle: 'Download processed Excel, PDF, Google Sheet template, and Code.gs.',
    primary: 'This page gives you export links for leadership reporting and Google Sheet setup.',
    action: 'Use this page to download files and share outputs.',
  },
}

function useData() {
  const [data, setData] = useState(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')

  const load = async () => {
    setLoading(true)
    setError('')

    try {
      const src = APPS_SCRIPT_URL
        ? `${APPS_SCRIPT_URL}?action=getAllCore`
        : `${API_BASE}/api/analysis/summary`

      const res = await fetch(src)
      const json = await res.json()

      if (!json.data && !json.summary && !json.agent_risk) {
        throw new Error(json.error || 'No usable dashboard data returned.')
      }

      setData(json.data ? json.data : json)
    } catch (e) {
      setError(e.message || 'Unable to load dashboard data')
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    load()
  }, [])

  return { data, loading, error, load }
}

function TooltipBox({ text, children }) {
  return (
    <span className="tooltipWrap">
      {children}
      <span className="tooltipBox">{text}</span>
    </span>
  )
}

function SourceButton() {
  return (
    <a
      href={GOOGLE_SHEET_URL}
      target="_blank"
      rel="noreferrer"
      className="sourceBtn"
      title="Open opscommand Google Sheet"
    >
      <HelpCircle size={16} /> Where is this data coming from?
    </a>
  )
}

function DateRangePill({ range }) {
  if (!range || !range.hasDates) {
    return (
      <div className="datePill datePillEmpty">
        <span className="datePillLabel">Date Range:</span>
        <span className="datePillValueEmpty">No report-date rows yet</span>
      </div>
    )
  }

  const label = String(range.label || '')
  const parts = label.includes('→')
    ? label.split('→').map((part) => part.trim())
    : [label]

  return (
    <div className="datePill">
      <span className="datePillLabel">Date Range:</span>

      {parts.length === 2 ? (
        <span className="dateRangeGroup">
          <span className="datePillDate">{parts[0]}</span>
          <span className="datePillArrow">→</span>
          <span className="datePillDate">{parts[1]}</span>
        </span>
      ) : (
        <span className="dateRangeGroup">
          <span className="datePillDate">{parts[0]}</span>
        </span>
      )}
    </div>
  )
}

function Sidebar({ active, setActive }) {
  return (
    <aside className="sidebar">
      <div className="brand">
        <div className="brandSmall">NAVIGATION</div>
        <h1>OpsCommand CEO View</h1>
        <p>Strong visibility for leadership, utilization, balance, mapping, and queue risk.</p>
      </div>

      <nav>
        {sections.map(([label, detail, Icon, badge]) => (
          <TooltipBox key={label} text={detail}>
            <button
              type="button"
              onClick={() => setActive(label)}
              className={`navItem ${active === label ? 'active' : ''}`}
            >
              <span className="navIcon">
                <Icon size={22} />
              </span>

              <span>
                <b>{label}</b>
                <small>{detail}</small>
              </span>

              {badge && <em>{badge}</em>}
            </button>
          </TooltipBox>
        ))}
      </nav>
    </aside>
  )
}

function Kpi({ label, value, sub, critical }) {
  return (
    <div className={`kpi ${critical ? 'critical' : ''}`}>
      <TooltipBox text={`${label}: ${sub}. Click source proof to open the opscommand Google Sheet.`}>
        <div>
          <span>{label}</span>
          <h3>{value}</h3>
          <p>{sub}</p>
        </div>
      </TooltipBox>

      <SourceButton />
    </div>
  )
}

function UploadPanel({ reload }) {
  const [files, setFiles] = useState([])
  const [msg, setMsg] = useState('')

  const upload = async () => {
    if (!files.length) {
      setMsg('Please select at least one Excel or ZIP file.')
      return
    }

    const fd = new FormData()
    ;[...files].forEach((file) => fd.append('files', file))

    setMsg('Uploading and reviewing Excel files...')

    try {
      const response = await fetch(`${API_BASE}/api/upload`, {
        method: 'POST',
        body: fd,
      })

      const json = await response.json()
      setMsg(json.message || 'Uploaded')

      if (typeof reload === 'function') {
        reload()
      }
    } catch (error) {
      setMsg(error.message || 'Upload failed')
    }
  }

  return (
    <div className="upload">
      <input type="file" multiple accept=".xlsx,.xls,.zip" onChange={(e) => setFiles(e.target.files)} />

      <button type="button" onClick={upload}>
        <Upload size={18} /> Upload Excel / ZIP
      </button>

      <span>{msg}</span>
    </div>
  )
}

function ExecutivePage({ data, reload }) {
  const normalized = normalizeDashboardData(data)

  const s = normalized.summary || {}
  const risks = normalized.agent_risk || []
  const vendor = normalized.vendor || []
  const queue = normalized.queue_pressure || []

  return (
    <>
      <UploadPanel reload={reload} />

      <div className="grid4">
        <Kpi label="Total Agents" value={s.total_agents ?? 0} sub="Agents Master roster count" />

        <Kpi label="Answered Calls" value={formatWhole(s.answered_calls)} sub="Service calls answered" />

        <Kpi
          label="Abandoned Calls"
          value={formatWhole(s.abandoned_calls)}
          sub="Service calls abandoned"
          critical
        />

        <Kpi
          label="Abandonment Rate"
          value={`${(Number(s.abandonment_rate || 0) * 100).toFixed(2)}%`}
          sub="Abandoned / Offered"
          critical={Number(s.abandonment_rate || 0) >= 0.1}
        />
      </div>

      <div className="grid2">
        <Card title="Vendor Command Center">
          <ResponsiveContainer width="100%" height={320}>
            <BarChart data={vendor}>
              <CartesianGrid strokeDasharray="3 3" stroke={COLORS.grid} />
              <XAxis dataKey="vendor" tick={{ fill: COLORS.white, fontSize: 14, fontWeight: 800 }} />
              <YAxis tick={{ fill: COLORS.white, fontSize: 14, fontWeight: 800 }} />
              <Tooltip />
              <Bar dataKey="risk_score" name="Risk Score" fill={COLORS.yellow} radius={[10, 10, 0, 0]} />
            </BarChart>
          </ResponsiveContainer>
        </Card>

        <Card title="Abandonment Rate by Hour">
          <ResponsiveContainer width="100%" height={320}>
            <RLineChart data={prepareQueueChartRows(queue)}>
              <CartesianGrid strokeDasharray="3 3" stroke={COLORS.grid} />
              <XAxis dataKey="display_hour" tick={{ fill: COLORS.white, fontSize: 14, fontWeight: 800 }} />
              <YAxis tick={{ fill: COLORS.white, fontSize: 14, fontWeight: 800 }} />
              <Tooltip />
              <Line
                type="monotone"
                dataKey="abandonment_percent"
                name="Abandonment Rate %"
                stroke={COLORS.yellow}
                strokeWidth={4}
                dot={{ r: 4, fill: COLORS.yellowStrong }}
              />
            </RLineChart>
          </ResponsiveContainer>
        </Card>
      </div>

      <RiskTable rows={risks} />
    </>
  )
}

function SectionPage({ active, data }) {
  const normalized = normalizeDashboardData(data)
  const config = pageConfig[active] || pageConfig['CEO Executive Summary']

  const tabRows = getRowsForPage(active, data, normalized)
  const risks = normalized.agent_risk || []
  const vendors = normalized.vendor || []
  const outbound = normalized.outbound || []
  const utilization = normalized.utilization_daily || []

  const pageStats = buildPageStats(active, {
    tabRows,
    risks,
    vendors,
    outbound,
    utilization,
    normalized,
  })

  if (active === 'Google Sheet Sync Center') {
    return <SyncCenter />
  }

  if (active === 'Export Center') {
    return <ExportCenter />
  }

  return (
    <>
      <Card title={config.title}>
        <div className="narrative">
          <p>{config.primary}</p>
          <p>
            <b>Leadership action:</b> {config.action}
          </p>
          <p>
            <b>Source tab:</b> {config.tab.replaceAll('_', ' ')}
          </p>
          <p>
            <a href={GOOGLE_SHEET_URL} target="_blank" rel="noreferrer" className="sheetLink">
              Open the opscommand Google Sheet
            </a>
          </p>
        </div>
      </Card>

      <div className="grid4">
        {pageStats.map((stat) => (
          <Kpi key={stat.label} label={stat.label} value={stat.value} sub={stat.sub} critical={stat.critical} />
        ))}
      </div>

      {renderPageVisual(active, {
        vendors,
        risks,
        outbound,
        utilization,
        tabRows,
      })}

      {renderPageTable(active, {
        risks,
        vendors,
        outbound,
        utilization,
        tabRows,
      })}
    </>
  )
}

function renderPageVisual(active, payload) {
  const { vendors, risks, outbound, utilization, tabRows } = payload

  if (active === 'Vendor Command Center') {
    return (
      <Card title="Vendor Risk Comparison">
        <ResponsiveContainer width="100%" height={340}>
          <BarChart data={vendors}>
            <CartesianGrid strokeDasharray="3 3" stroke={COLORS.grid} />
            <XAxis dataKey="vendor" tick={{ fill: COLORS.white, fontSize: 14, fontWeight: 800 }} />
            <YAxis tick={{ fill: COLORS.white, fontSize: 14, fontWeight: 800 }} />
            <Tooltip />
            <Bar dataKey="risk_score" name="Risk Score" fill={COLORS.yellow} radius={[10, 10, 0, 0]} />
          </BarChart>
        </ResponsiveContainer>
      </Card>
    )
  }

  if (active === 'Outbound Phone Time') {
    return (
      <Card title="Outbound Phone Hours by Agent">
        <ResponsiveContainer width="100%" height={340}>
          <BarChart data={outbound.slice(0, 25)}>
            <CartesianGrid strokeDasharray="3 3" stroke={COLORS.grid} />
            <XAxis dataKey="agent_name" hide />
            <YAxis tick={{ fill: COLORS.white, fontSize: 14, fontWeight: 800 }} />
            <Tooltip />
            <Bar dataKey="outbound_hours" name="Outbound Hours" fill={COLORS.yellow} radius={[10, 10, 0, 0]} />
          </BarChart>
        </ResponsiveContainer>
      </Card>
    )
  }

  if (active === 'Break Time Risk') {
    return (
      <Card title="Highest Break %">
        <ResponsiveContainer width="100%" height={340}>
          <BarChart data={risks.slice(0, 25)}>
            <CartesianGrid strokeDasharray="3 3" stroke={COLORS.grid} />
            <XAxis dataKey="agent_name" hide />
            <YAxis tick={{ fill: COLORS.white, fontSize: 14, fontWeight: 800 }} />
            <Tooltip />
            <Bar dataKey="break_percent" name="Break %" fill={COLORS.orange} radius={[10, 10, 0, 0]} />
          </BarChart>
        </ResponsiveContainer>
      </Card>
    )
  }

  if (
    active === 'AUX / Break / Available / Offline' ||
    active === 'Jim Utilization Scope' ||
    active === 'Logged Out / Offline Review'
  ) {
    return (
      <Card title="Utilization Status Mix">
        <ResponsiveContainer width="100%" height={340}>
          <BarChart data={utilization.slice(0, 35)}>
            <CartesianGrid strokeDasharray="3 3" stroke={COLORS.grid} />
            <XAxis dataKey="agent_name" hide />
            <YAxis tick={{ fill: COLORS.white, fontSize: 14, fontWeight: 800 }} />
            <Tooltip />
            <Bar dataKey="on_call_hours" name="On Call Hours" fill={COLORS.green} radius={[6, 6, 0, 0]} />
            <Bar dataKey="available_hours" name="Available Hours" fill={COLORS.blue} radius={[6, 6, 0, 0]} />
            <Bar dataKey="break_hours" name="Break Hours" fill={COLORS.orange} radius={[6, 6, 0, 0]} />
            <Bar dataKey="offline_hours" name="Offline Hours" fill={COLORS.pink} radius={[6, 6, 0, 0]} />
          </BarChart>
        </ResponsiveContainer>
      </Card>
    )
  }

  if (active === 'Queue Pressure Intelligence' || active === 'Abandonment + Offered Calls') {
    return (
      <Card title="Abandonment Rate by Hour">
        <ResponsiveContainer width="100%" height={420}>
          <RLineChart data={prepareQueueChartRows(tabRows)}>
            <CartesianGrid strokeDasharray="3 3" stroke={COLORS.grid} />
            <XAxis dataKey="display_hour" tick={{ fill: COLORS.white, fontSize: 14, fontWeight: 800 }} />
            <YAxis tick={{ fill: COLORS.white, fontSize: 14, fontWeight: 800 }} />
            <Tooltip />
            <Line
              type="monotone"
              dataKey="abandonment_percent"
              name="Abandonment Rate %"
              stroke={COLORS.yellow}
              strokeWidth={4}
              dot={{ r: 4, fill: COLORS.yellowStrong }}
            />
          </RLineChart>
        </ResponsiveContainer>
      </Card>
    )
  }

  return (
    <Card title={`${active} Detail View`}>
      <div className="narrative">
        <p>This page is connected to the related Google Sheet tab and shows the records available for this section.</p>
        <p>
          Rows available for this page: <b>{tabRows.length}</b>
        </p>
      </div>
    </Card>
  )
}

function renderPageTable(active, payload) {
  const { risks, vendors, outbound, utilization, tabRows } = payload

  if (
    active === 'Agent Balance & Queue Risk' ||
    active === 'Agent Drilldown' ||
    active === 'Break Time Risk' ||
    active === 'Available But Not Getting Calls' ||
    active === 'Logged Out / Offline Review' ||
    active === 'Routing / Skill Assignment Risk'
  ) {
    return <RiskTable rows={risks} />
  }

  if (active === 'Vendor Command Center') {
    return <GenericTable title="Vendor Summary Rows" rows={vendors} />
  }

  if (active === 'Outbound Phone Time') {
    return <GenericTable title="Outbound Calls Rows" rows={outbound} />
  }

  if (active === 'Jim Utilization Scope' || active === 'AUX / Break / Available / Offline') {
    return <GenericTable title="Utilization Rows" rows={utilization} />
  }

  return <GenericTable title={`${active} Source Rows`} rows={tabRows} />
}

function GenericTable({ title, rows = [] }) {
  const visibleRows = rows.slice(0, 80)

  const columns = useMemo(() => {
    const keys = new Set()
    visibleRows.slice(0, 10).forEach((row) => {
      Object.keys(row || {}).forEach((key) => {
        if (!key.startsWith('__')) keys.add(key)
      })
    })
    return Array.from(keys).slice(0, 10)
  }, [visibleRows])

  return (
    <Card title={title}>
      <div className="tableWrap">
        <table>
          <thead>
            <tr>
              {columns.map((column) => (
                <th key={column}>{column.replaceAll('_', ' ')}</th>
              ))}
            </tr>
          </thead>

          <tbody>
            {visibleRows.length === 0 && (
              <tr>
                <td colSpan={Math.max(columns.length, 1)}>No rows found yet for this section.</td>
              </tr>
            )}

            {visibleRows.map((row, index) => (
              <tr key={index}>
                {columns.map((column) => (
                  <td key={column}>{formatCell(row[column])}</td>
                ))}
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </Card>
  )
}

function RiskTable({ rows = [] }) {
  return (
    <Card title="Agent Balance & Queue Risk">
      <div className="tableWrap">
        <table>
          <thead>
            <tr>
              {[
                'Agent',
                'Vendor',
                'Risk',
                'Phone %',
                'Available %',
                'Break %',
                'Offline %',
                'Calls/Phone Hr',
                'Action',
              ].map((header) => (
                <th key={header}>
                  <TooltipBox text={`${header}: leadership view with Google Sheet source proof.`}>{header}</TooltipBox>
                </th>
              ))}
            </tr>
          </thead>

          <tbody>
            {rows.length === 0 && (
              <tr>
                <td colSpan="9">No agent risk rows found yet.</td>
              </tr>
            )}

            {rows.slice(0, 80).map((row, index) => (
              <tr key={index}>
                <td>{row.agent_name || row.agent_id || 'Unknown'}</td>
                <td>{row.vendor_normalized || row.vendor || 'Unknown'}</td>
                <td>
                  <span className={`risk ${String(row.risk_level || '').replaceAll(' ', '')}`}>
                    {row.risk_score ?? row.break_abuse_review_priority ?? 'Review'}{' '}
                    {row.risk_level || row.review_signal || ''}
                  </span>
                </td>
                <td>{pct(row.phone_pct || row.phone_percent)}</td>
                <td>{pct(row.available_pct || row.available_percent)}</td>
                <td>{pct(row.break_pct || row.break_percent)}</td>
                <td>{pct(row.offline_pct || row.offline_percent)}</td>
                <td>{num(row.calls_per_on_call_hour)}</td>
                <td>
                  <ExplainRisk row={row} />
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </Card>
  )
}

function ExplainRisk({ row }) {
  const [open, setOpen] = useState(false)

  return (
    <>
      <button className="explain" type="button" onClick={() => setOpen(true)}>
        Explain
      </button>

      {open && (
        <Modal title={`Leadership-safe risk explanation — ${row.agent_name || 'Agent'}`} onClose={() => setOpen(false)}>
          <div className="warning">This is a coaching and validation signal, not a final disciplinary conclusion.</div>

          <div className="modalText">
            <h3>Agent</h3>
            <p>{row.agent_name || row.agent_id || 'Unknown agent'}</p>

            <h3>Vendor</h3>
            <p>{row.vendor_normalized || row.vendor || 'Unknown vendor'}</p>

            <h3>What was detected</h3>
            <p>
              {row.detected ||
                row.what_was_detected ||
                row.review_signal ||
                'The utilization pattern shows high break time, high availability, low on-call time, offline time, or a source mapping issue.'}
            </p>

            <h3>Why it matters</h3>
            <p>
              This helps leadership confirm whether agents are spending too much time On Break or whether the behavior
              is explained by overnight coverage, low call volume, routing, coaching, meetings, or system issues.
            </p>

            <h3>Before blaming the agent</h3>
            <p>
              Validate break policy, lunch, coaching, meeting time, system issues, overnight coverage, queue assignment,
              and vendor notes.
            </p>

            <h3>Source</h3>
            <p>
              <a href={GOOGLE_SHEET_URL} target="_blank" rel="noreferrer" className="sheetLink">
                Open opscommand Google Sheet
              </a>
            </p>
          </div>
        </Modal>
      )}
    </>
  )
}

function Modal({ title, onClose, children }) {
  return (
    <div className="modalBack">
      <div className="modal">
        <div className="modalHead">
          <h2>{title}</h2>
          <button type="button" onClick={onClose}>
            <X />
          </button>
        </div>

        {children}
      </div>
    </div>
  )
}

function Card({ title, children }) {
  return (
    <section className="card">
      <div className="cardHead">
        <TooltipBox text={`${title}: click source proof to open the opscommand Google Sheet.`}>
          <h2>{title}</h2>
        </TooltipBox>

        <SourceButton />
      </div>

      {children}
    </section>
  )
}

function SyncCenter() {
  const [health, setHealth] = useState(null)

  const test = async () => {
    try {
      const url = APPS_SCRIPT_URL ? `${APPS_SCRIPT_URL}?action=health` : `${API_BASE}/api/health`
      const response = await fetch(url)
      setHealth(await response.json())
    } catch (e) {
      setHealth({ success: false, error: e.message })
    }
  }

  const tabs = [
    'Agents_Master',
    'Agent_Utilization_Summary',
    'Break_Risk_Review',
    'Utilization_Daily',
    'Utilization_Hourly',
    'Utilization_Agent_Status',
    'Outbound_Calls',
    'Service_Calls_Hourly',
    'Service_Calls_Daily',
    'Service_Queue_Summary',
    'Queue_Pressure_Risk',
    'Agent_Balance_Risk',
    'Break_Time_Risk',
    'Available_Routing_Risk',
    'Offline_Risk',
    'Vendor_Targets',
    'Data_Source_Guide',
    'Data_Quality_Audit',
    'Import_History',
    'Executive_Report',
    'Red_Flags',
    'Recommendations',
    'Apps_Script_Config',
  ]

  return (
    <Card title="Google Sheet Sync Center">
      <div className="sync">
        <p>
          <b>opscommand Google Sheet:</b>{' '}
          <a href={GOOGLE_SHEET_URL} target="_blank" rel="noreferrer">
            Open Google Sheet
          </a>
        </p>

        <p>
          <b>Apps Script URL:</b> {APPS_SCRIPT_URL || 'Set VITE_GOOGLE_SHEET_API_URL in /client/.env'}
        </p>

        <button type="button" onClick={test}>
          <RefreshCcw size={18} /> Test endpoint
        </button>

        {health && <pre>{JSON.stringify(health, null, 2)}</pre>}

        <div className="tagGrid">
          {tabs.map((tab) => (
            <span key={tab}>{tab}</span>
          ))}
        </div>
      </div>
    </Card>
  )
}

function ExportCenter() {
  return (
    <Card title="Export Center">
      <div className="sync">
        <p>Download the files generated by the Python backend.</p>

        <div className="actions">
          <a href={`${API_BASE}/api/export/google-sheet-template`}>Download Google Sheet Template</a>
          <a href={`${API_BASE}/api/export/code-gs`}>Download Code.gs</a>
          <a href={`${API_BASE}/api/export/excel`}>Download Processed Excel</a>
          <a href={`${API_BASE}/api/export/pdf`}>Download PDF</a>
          <a href={GOOGLE_SHEET_URL} target="_blank" rel="noreferrer">
            Open opscommand Google Sheet
          </a>
        </div>
      </div>
    </Card>
  )
}

function normalizeDashboardData(data) {
  if (!data) return {}

  if (data.summary || data.agent_risk || data.vendor) return data

  const agents = data.Agents_Master || []
  const agentUtilization = data.Agent_Utilization_Summary || []
  const breakRiskReview = data.Break_Risk_Review || []
  const utilizationDaily = agentUtilization.length > 0 ? agentUtilization : data.Utilization_Daily || []
  const utilizationHourly = data.Utilization_Hourly || []
  const utilizationStatus = data.Utilization_Agent_Status || []
  const outbound = data.Outbound_Calls || []

  const rosterAgentCount = countRosterAgents(agents)

  const risks =
    agentUtilization.length > 0
      ? agentUtilization
      : data.Agent_Balance_Risk?.length > 0
        ? data.Agent_Balance_Risk
        : breakRiskReview.length > 0
          ? breakRiskReview
          : data.Break_Time_Risk || []

  const vendors = buildVendorSummaryFromRows(data.Vendor_Summary || [], agentUtilization)

  const queue =
    data.Queue_Pressure_Risk?.length > 0
      ? data.Queue_Pressure_Risk
      : data.Service_Calls_Hourly?.length > 0
        ? data.Service_Calls_Hourly
        : []

  const serviceHourly = data.Service_Calls_Hourly || []

  const phoneHours =
    sum(utilizationDaily, 'on_call_hours') ||
    sum(utilizationDaily, 'phone_hours') ||
    sum(utilizationHourly, 'on_call_hours')

  const availableHours = sum(utilizationDaily, 'available_hours') || sum(utilizationHourly, 'available_hours')
  const breakHours = sum(utilizationDaily, 'break_hours') || sum(utilizationHourly, 'break_hours')
  const offlineHours = sum(utilizationDaily, 'offline_hours') || sum(utilizationHourly, 'offline_hours')
  const outboundHours = sum(outbound, 'outbound_hours')
  const outboundCalls = sum(outbound, 'outbound_answered_calls')

  const answeredCalls = sum(serviceHourly, 'answered_calls')
  const abandonedCalls = sum(serviceHourly, 'abandoned_calls')
  const offeredCalls = sum(serviceHourly, 'offered_calls')
  const abandonmentRate = offeredCalls > 0 ? abandonedCalls / offeredCalls : 0

  return {
    summary: {
      total_agents:
        rosterAgentCount > 0
          ? rosterAgentCount
          : uniqueCount(agentUtilization, 'agent_name'),

      phone_hours: phoneHours,
      available_hours: availableHours,
      break_hours: breakHours,
      offline_hours: offlineHours,
      outbound_phone_hours: outboundHours,
      outbound_answered_calls: outboundCalls,
      answered_calls: answeredCalls,
      abandoned_calls: abandonedCalls,
      offered_calls: offeredCalls,
      abandonment_rate: abandonmentRate,
    },
    agents,
    agent_utilization: agentUtilization,
    break_risk_review: breakRiskReview,
    utilization_daily: utilizationDaily,
    utilization_hourly: utilizationHourly,
    utilization_status: utilizationStatus,
    outbound,
    agent_risk: risks,
    vendor: vendors,
    queue_pressure: queue,
    service_calls_hourly: serviceHourly,
  }
}

function buildVendorSummaryFromRows(vendorRows = [], agentRows = []) {
  if (vendorRows.length > 0) {
    return vendorRows.map((row) => ({
      ...row,
      vendor: row.vendor || row.vendor_normalized,
      risk_score: Number(row.vendor_risk_score || row.risk_score || row.break_percent || 0),
    }))
  }

  const grouped = {}

  agentRows.forEach((row) => {
    const vendor = row.vendor_normalized || row.vendor || 'Unknown'

    if (!grouped[vendor]) {
      grouped[vendor] = {
        vendor,
        vendor_normalized: vendor,
        agents: new Set(),
        on_call_hours: 0,
        available_hours: 0,
        break_hours: 0,
        offline_hours: 0,
        logged_hours: 0,
      }
    }

    grouped[vendor].agents.add(row.agent_name || row.agent_id || Math.random())
    grouped[vendor].on_call_hours += Number(row.on_call_hours || row.phone_hours || 0)
    grouped[vendor].available_hours += Number(row.available_hours || 0)
    grouped[vendor].break_hours += Number(row.break_hours || 0)
    grouped[vendor].offline_hours += Number(row.offline_hours || 0)
    grouped[vendor].logged_hours += Number(row.logged_hours || 0)
  })

  return Object.values(grouped).map((row) => {
    const breakPercent = row.logged_hours > 0 ? row.break_hours / row.logged_hours : 0

    return {
      ...row,
      roster_agents: row.agents.size,
      risk_score: Math.round(breakPercent * 100),
      break_percent: breakPercent,
    }
  })
}

function getRowsForPage(active, rawData, normalized) {
  if (!rawData) return []

  const config = pageConfig[active]
  if (!config) return []

  if (rawData[config.tab] && rawData[config.tab].length > 0) return rawData[config.tab]

  if (active === 'Abandonment + Offered Calls' || active === 'Queue Pressure Intelligence') {
    if (rawData.Queue_Pressure_Risk && rawData.Queue_Pressure_Risk.length > 0) return rawData.Queue_Pressure_Risk
    if (rawData.Service_Calls_Hourly && rawData.Service_Calls_Hourly.length > 0) return rawData.Service_Calls_Hourly
  }

  const fallbacks = {
    'Jim Utilization Scope': rawData.Agent_Utilization_Summary || normalized.utilization_daily,
    'Agent Balance & Queue Risk': rawData.Agent_Utilization_Summary || normalized.agent_risk,
    'Queue Pressure Intelligence': normalized.queue_pressure,
    'Abandonment + Offered Calls': normalized.queue_pressure,
    'Agent Drilldown': rawData.Agent_Utilization_Summary || normalized.agent_risk,
    'Outbound Phone Time': normalized.outbound,
    'AUX / Break / Available / Offline': rawData.Agent_Utilization_Summary || normalized.utilization_daily,
    'Break Time Risk': rawData.Break_Risk_Review || normalized.agent_risk,
    'Available But Not Getting Calls': rawData.Agent_Utilization_Summary || normalized.agent_risk,
    'Logged Out / Offline Review': rawData.Agent_Utilization_Summary || normalized.agent_risk,
    'Routing / Skill Assignment Risk': rawData.Agent_Utilization_Summary || normalized.agent_risk,
    'Vendor Command Center': normalized.vendor,
  }

  return fallbacks[active] || []
}

function buildPageStats(active, payload) {
  const { tabRows, risks, vendors, outbound, normalized } = payload
  const summary = normalized.summary || {}

  const defaultStats = [
    { label: 'Rows Found', value: tabRows.length, sub: 'Rows available for this page' },
    { label: 'Agents Reviewed', value: risks.length, sub: 'Agent risk rows' },
    { label: 'Vendors', value: vendors.length, sub: 'Vendor summary rows' },
    { label: 'Data Source', value: 'Sheet', sub: 'opscommand Google Sheet' },
  ]

  if (active === 'Abandonment + Offered Calls' || active === 'Queue Pressure Intelligence') {
    const queueRows = normalized.service_calls_hourly?.length > 0 ? normalized.service_calls_hourly : tabRows

    const answeredCalls = sum(queueRows, 'answered_calls')
    const abandonedCalls = sum(queueRows, 'abandoned_calls')
    const offeredCalls = sum(queueRows, 'offered_calls')
    const abandonmentRate = offeredCalls > 0 ? abandonedCalls / offeredCalls : 0

    return [
      { label: 'Answered Calls', value: formatWhole(answeredCalls), sub: 'Calls answered from Service Calls Hourly' },
      {
        label: 'Abandoned Calls',
        value: formatWhole(abandonedCalls),
        sub: 'Calls abandoned from Service Calls Hourly',
        critical: true,
      },
      { label: 'Offered Calls', value: formatWhole(offeredCalls), sub: 'Answered + Abandoned' },
      {
        label: 'Abandonment Rate',
        value: `${(abandonmentRate * 100).toFixed(2)}%`,
        sub: 'Abandoned / Offered',
        critical: abandonmentRate >= 0.1,
      },
    ]
  }

  if (active === 'Jim Utilization Scope' || active === 'AUX / Break / Available / Offline') {
    return [
      { label: 'Phone Hours', value: formatOneDecimal(summary.phone_hours), sub: 'On Call minutes divided by 60' },
      { label: 'Available Hours', value: formatOneDecimal(summary.available_hours), sub: 'Available minutes divided by 60' },
      { label: 'Break Hours', value: formatOneDecimal(summary.break_hours), sub: 'Break minutes divided by 60', critical: true },
      { label: 'Offline Hours', value: formatOneDecimal(summary.offline_hours), sub: 'Offline minutes divided by 60' },
    ]
  }

  if (active === 'Outbound Phone Time') {
    return [
      { label: 'Outbound Rows', value: outbound.length, sub: 'Outbound records' },
      {
        label: 'Outbound Hours',
        value: formatOneDecimal(summary.outbound_phone_hours),
        sub: 'Outbound minutes divided by 60',
      },
      { label: 'Outbound Calls', value: formatWhole(summary.outbound_answered_calls), sub: 'Outbound answered calls' },
      { label: 'Source', value: 'Sheet', sub: 'Outbound Calls tab' },
    ]
  }

  if (active === 'Break Time Risk') {
    return [
      { label: 'Risk Rows', value: risks.length, sub: 'Agent break review rows', critical: true },
      { label: 'Break Hours', value: formatOneDecimal(summary.break_hours), sub: 'Total break hours', critical: true },
      { label: 'Main Goal', value: 'Break', sub: 'Confirm no On Break abuse' },
      { label: 'Action', value: 'Validate', sub: 'Review before discipline' },
    ]
  }

  if (active === 'Vendor Command Center') {
    return [
      { label: 'Vendors', value: vendors.length, sub: 'Vendors loaded' },
      { label: 'Total Agents', value: summary.total_agents || 0, sub: 'Agents Master roster count' },
      { label: 'Phone Hours', value: formatOneDecimal(summary.phone_hours), sub: 'On Call hours' },
      { label: 'Break Hours', value: formatOneDecimal(summary.break_hours), sub: 'Break hours', critical: true },
    ]
  }

  return defaultStats
}

function buildDateRangeForPage(active, rawData, normalized) {
  if (!rawData) return { hasDates: false, label: 'No data loaded' }

  const serviceRows =
    rawData.Service_Calls_Hourly?.length > 0
      ? rawData.Service_Calls_Hourly
      : rawData.Queue_Pressure_Risk?.length > 0
        ? rawData.Queue_Pressure_Risk
        : normalized.queue_pressure || []

  const utilizationRows =
    rawData.Agent_Utilization_Summary?.length > 0
      ? rawData.Agent_Utilization_Summary
      : rawData.Utilization_Daily?.length > 0
        ? rawData.Utilization_Daily
        : normalized.utilization_daily || []

  const breakRows =
    rawData.Break_Risk_Review?.length > 0
      ? rawData.Break_Risk_Review
      : rawData.Break_Time_Risk?.length > 0
        ? rawData.Break_Time_Risk
        : normalized.agent_risk || []

  const outboundRows = rawData.Outbound_Calls || normalized.outbound || []

  const pageRows = {
    'CEO Executive Summary': [...serviceRows, ...utilizationRows, ...outboundRows],
    'Vendor Command Center': [...utilizationRows, ...outboundRows],
    'Jim Utilization Scope': utilizationRows,
    'Agent Balance & Queue Risk': utilizationRows,
    'Queue Pressure Intelligence': serviceRows,
    'Abandonment + Offered Calls': serviceRows,
    'Mapping Coverage': rawData.Mapping_Coverage || [],
    'Agent Drilldown': utilizationRows,
    'Outbound Phone Time': outboundRows,
    'AUX / Break / Available / Offline': utilizationRows,
    'Break Time Risk': breakRows,
    'Available But Not Getting Calls': utilizationRows,
    'Logged Out / Offline Review': utilizationRows,
    'Routing / Skill Assignment Risk': utilizationRows,
    'Data Quality & Trust Score': rawData.Data_Quality_Audit || [],
    'Google Sheet Sync Center': rawData.Import_History || [],
    'Leadership Recommendations': rawData.Recommendations || [],
    'Raw Data Explorer': utilizationRows,
    'Export Center': rawData.Import_History || [],
  }

  const rows = pageRows[active] || getRowsForPage(active, rawData, normalized) || []
  return getDateRangeFromRows(rows)
}

function getDateRangeFromRows(rows = []) {
  const dates = rows
    .map((row) => parseDashboardDate(row.report_date || row.schedule_date || row.date))
    .filter(Boolean)
    .sort((a, b) => a.getTime() - b.getTime())

  if (dates.length === 0) return { hasDates: false, label: 'No report-date rows yet' }

  const start = dates[0]
  const end = dates[dates.length - 1]

  return {
    hasDates: true,
    start,
    end,
    label:
      start.toDateString() === end.toDateString()
        ? formatDashboardDate(start)
        : `${formatDashboardDate(start)} → ${formatDashboardDate(end)}`,
  }
}

function parseDashboardDate(value) {
  if (!value) return null

  if (value instanceof Date && !Number.isNaN(value.getTime())) return value

  const text = String(value).trim()
  if (!text) return null

  const cleaned = text.replace(' 00:00:00', '').replace('T00:00:00', '')
  const parsed = new Date(cleaned)

  if (!Number.isNaN(parsed.getTime()) && parsed.getFullYear() >= 2000) return parsed

  return null
}

function formatDashboardDate(dateValue) {
  return dateValue.toLocaleDateString('en-US', {
    month: 'short',
    day: 'numeric',
    year: 'numeric',
  })
}

function prepareQueueChartRows(rows = []) {
  return rows.slice(0, 80).map((row) => ({
    ...row,
    display_hour: formatHourFromRow(row),
    abandonment_percent: Number(row.abandonment_rate || 0) * 100,
  }))
}

function formatHourFromRow(row) {
  const hour = Number(row.hour)

  if (!Number.isNaN(hour)) {
    const suffix = hour >= 12 ? 'PM' : 'AM'
    let displayHour = hour % 12
    if (displayHour === 0) displayHour = 12
    return `${displayHour}:00 ${suffix}`
  }

  return String(row.hour_label || '')
    .replace('1899-12-30 ', '')
    .replace('1899-12-31 ', '')
    .replace(':00:00', ':00')
}

function sum(rows, key) {
  return rows.reduce((total, row) => total + Number(row[key] || 0), 0)
}

function uniqueCount(rows, key) {
  const values = new Set()
  rows.forEach((row) => {
    const value = String(row[key] || '').trim()
    if (value) values.add(value)
  })
  return values.size
}

function countRosterAgents(rows = []) {
  return rows.filter((row) => {
    const agentName = String(
      row.agent_name ||
        row.name ||
        row.full_name ||
        row.Agent ||
        row['Agent Name'] ||
        ''
    ).trim()

    const agentId = String(
      row.agent_id ||
        row.hp_id ||
        row.id ||
        row.Agent_ID ||
        row['Agent ID'] ||
        ''
    ).trim()

    const status = String(row.status || row.Status || '').trim().toLowerCase()

    const hasAgentIdentity = agentName.length > 0 || agentId.length > 0
    const isNotTotalRow =
      agentName.toLowerCase() !== 'total' &&
      agentName.toLowerCase() !== 'grand total' &&
      agentId.toLowerCase() !== 'total' &&
      agentId.toLowerCase() !== 'grand total'

    const isNotBlankStatus = status !== 'blank'

    return hasAgentIdentity && isNotTotalRow && isNotBlankStatus
  }).length
}

function formatOneDecimal(value) {
  const number = Number(value || 0)
  return number.toFixed(1)
}

function formatWhole(value) {
  const number = Number(value || 0)
  return Math.round(number).toLocaleString()
}

function pct(value) {
  if (value === null || value === undefined || value === '') return '—'

  const number = Number(value)
  if (Number.isNaN(number)) return '—'
  if (number <= 1) return `${(number * 100).toFixed(1)}%`

  return `${number.toFixed(1)}%`
}

function num(value) {
  if (value === null || value === undefined || value === '') return '—'

  const number = Number(value)
  if (Number.isNaN(number)) return '—'

  return number.toFixed(2)
}

function formatCell(value) {
  if (value === null || value === undefined || value === '') return '—'
  if (typeof value === 'number') {
    if (value > 0 && value < 1) return `${(value * 100).toFixed(2)}%`
    return String(value)
  }
  if (typeof value === 'object') return JSON.stringify(value)
  return String(value)
}

function LoadingScreen() {
  const [messageIndex, setMessageIndex] = useState(0)

  useEffect(() => {
    const timer = setInterval(() => {
      setMessageIndex((current) => (current + 1) % LOADING_MESSAGES.length)
    }, 4000)

    return () => clearInterval(timer)
  }, [])

  return (
    <div className="loadingScreen">
      <div className="loadingCard">
        <img src={LOADING_GIF_URL} alt="Loading OpsCommand CEO View" />

        <div className="loadingText">
          <span className="loadingEyebrow">OpsCommand is warming up 🦅</span>
          <h2>Loading CEO View</h2>
          <p>{LOADING_MESSAGES[messageIndex]}</p>
        </div>
      </div>
    </div>
  )
}

function App() {
  const { data, loading, error, load } = useData()
  const [active, setActive] = useState('CEO Executive Summary')

  const normalizedForDates = useMemo(() => normalizeDashboardData(data), [data])
  const activeDateRange = useMemo(
    () => buildDateRangeForPage(active, data, normalizedForDates),
    [active, data, normalizedForDates]
  )

  return (
    <div className="app">
      <Sidebar active={active} setActive={setActive} />

      <main className="mainWithEaglesBg">
        <div className="top">
          <div>
            <span className="eyebrow">Operations Quality + WFM Assurance</span>
            <h1>{active}</h1>
            <p className="pageSubtitle">{pageConfig[active]?.subtitle || ''}</p>
          </div>

          <div className="topPills">
            <div className="sourcePill">Source: opscommand Google Sheet</div>
            <DateRangePill range={activeDateRange} />
          </div>
        </div>

        {loading && <LoadingScreen />}

        {error && <div className="warning">{error}</div>}

        {!loading &&
          !error &&
          (active === 'CEO Executive Summary' ? (
            <ExecutivePage data={data} reload={load} />
          ) : (
            <SectionPage active={active} data={data} />
          ))}
      </main>
    </div>
  )
}

createRoot(document.getElementById('root')).render(<App />)