import { useMemo, useState } from 'react'

const STATUS_COLORS = {
  likely_fabricated: '#dc2626',
  inconsistent: '#dc2626',
  does_not_support: '#ea580c',
  partially_supports_but_overstated: '#d97706',
  requires_legal_analysis: '#7c3aed',
  partially_supported: '#ca8a04',
  could_not_verify: '#6b7280',
  supports: '#16a34a',
  consistent: '#16a34a',
}

const styles = {
  page: {
    minHeight: '100vh',
    background: '#f8fafc',
    color: '#111827',
    fontFamily: 'Inter, ui-sans-serif, system-ui, -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif',
  },
  shell: {
    maxWidth: 1040,
    margin: '0 auto',
    padding: '32px 20px 56px',
  },
  topbar: {
    display: 'flex',
    justifyContent: 'space-between',
    alignItems: 'center',
    gap: 16,
    flexWrap: 'wrap',
    marginBottom: 22,
  },
  titleBlock: {
    minWidth: 260,
  },
  title: {
    margin: 0,
    fontSize: 34,
    lineHeight: 1.1,
    letterSpacing: 0,
  },
  subtitle: {
    margin: '8px 0 0',
    color: '#4b5563',
    fontSize: 15,
  },
  button: {
    border: 0,
    borderRadius: 8,
    background: '#111827',
    color: '#fff',
    padding: '11px 18px',
    fontSize: 15,
    fontWeight: 700,
    cursor: 'pointer',
    minWidth: 132,
  },
  disabledButton: {
    background: '#6b7280',
    cursor: 'not-allowed',
  },
  section: {
    marginTop: 22,
  },
  sectionTitle: {
    margin: '0 0 12px',
    fontSize: 20,
    lineHeight: 1.25,
    letterSpacing: 0,
  },
  statsGrid: {
    display: 'grid',
    gridTemplateColumns: 'repeat(auto-fit, minmax(150px, 1fr))',
    gap: 12,
  },
  stat: {
    background: '#fff',
    border: '1px solid #e5e7eb',
    borderRadius: 8,
    padding: 14,
  },
  statLabel: {
    display: 'block',
    color: '#6b7280',
    fontSize: 12,
    fontWeight: 700,
    textTransform: 'uppercase',
    letterSpacing: 0,
  },
  statValue: {
    display: 'block',
    marginTop: 8,
    fontSize: 26,
    fontWeight: 800,
  },
  memo: {
    margin: 0,
    background: '#fff',
    borderLeft: '5px solid #111827',
    padding: '18px 20px',
    color: '#1f2937',
    lineHeight: 1.6,
  },
  list: {
    display: 'grid',
    gap: 12,
  },
  card: {
    background: '#fff',
    border: '1px solid #e5e7eb',
    borderRadius: 8,
    padding: 16,
  },
  cardHeader: {
    display: 'flex',
    justifyContent: 'space-between',
    gap: 12,
    alignItems: 'flex-start',
    flexWrap: 'wrap',
  },
  cardTitle: {
    margin: 0,
    fontSize: 17,
    lineHeight: 1.3,
    letterSpacing: 0,
  },
  muted: {
    color: '#6b7280',
    fontSize: 13,
  },
  badge: {
    display: 'inline-flex',
    alignItems: 'center',
    borderRadius: 999,
    color: '#fff',
    fontSize: 12,
    fontWeight: 800,
    padding: '4px 9px',
    whiteSpace: 'nowrap',
  },
  confidenceTrack: {
    height: 8,
    borderRadius: 999,
    background: '#e5e7eb',
    overflow: 'hidden',
    marginTop: 10,
  },
  confidenceFill: {
    height: '100%',
    borderRadius: 999,
  },
  split: {
    display: 'grid',
    gridTemplateColumns: 'repeat(auto-fit, minmax(260px, 1fr))',
    gap: 12,
    marginTop: 12,
  },
  panel: {
    border: '1px solid #e5e7eb',
    borderRadius: 8,
    padding: 12,
    background: '#f9fafb',
  },
  panelLabel: {
    display: 'block',
    marginBottom: 6,
    color: '#6b7280',
    fontSize: 12,
    fontWeight: 800,
    textTransform: 'uppercase',
    letterSpacing: 0,
  },
  details: {
    marginTop: 12,
  },
  summary: {
    cursor: 'pointer',
    color: '#374151',
    fontWeight: 700,
  },
  empty: {
    background: '#fff',
    border: '1px dashed #cbd5e1',
    borderRadius: 8,
    padding: 18,
    color: '#64748b',
  },
  error: {
    background: '#fef2f2',
    color: '#991b1b',
    border: '1px solid #fecaca',
    borderRadius: 8,
    padding: 14,
    marginTop: 18,
  },
}

function formatPercent(value) {
  const number = Number(value)
  if (!Number.isFinite(number)) return '0%'
  return `${Math.round(number * 100)}%`
}

function confidenceColor(value) {
  const number = Number(value)
  if (number > 0.7) return '#dc2626'
  if (number >= 0.4) return '#ea580c'
  return '#6b7280'
}

function StatusBadge({ value }) {
  const label = value || 'unknown'
  return (
    <span style={{ ...styles.badge, background: STATUS_COLORS[label] || '#6b7280' }}>
      {label}
    </span>
  )
}

function ConfidenceBar({ value }) {
  const width = Math.max(0, Math.min(100, Number(value || 0) * 100))
  return (
    <div>
      <div style={styles.confidenceTrack}>
        <div
          style={{
            ...styles.confidenceFill,
            width: `${width}%`,
            background: confidenceColor(Number(value || 0)),
          }}
        />
      </div>
      <span style={styles.muted}>{formatPercent(value)} confidence</span>
    </div>
  )
}

function SummaryBar({ report }) {
  const s = report.summary ?? {}
  const stats = [
    ['Likely Fabricated', s.likely_fabricated ?? 0],
    ['Citation Issues', s.verified_citation_issues ?? 0],
    ['Fact Inconsistencies', s.fact_inconsistencies ?? 0],
    ['Legal Analysis Required', s.legal_analysis_required ?? 0],
    ['Critical Findings', s.critical_findings ?? 0],
    ['Unverified Citations', s.unverified_citations ?? 0],
    ['Verified Avg Confidence', Number(s.verified_avg_confidence || 0).toFixed(2)],
  ]

  return (
    <>
      <section style={styles.statsGrid}>
        {stats.map(([label, value]) => (
          <div key={label} style={styles.stat}>
            <span style={styles.statLabel}>{label}</span>
            <strong style={styles.statValue}>{value}</strong>
          </div>
        ))}
      </section>
      <p style={{ margin: '0 0 20px', fontSize: 13, color: '#6b7280' }}>
        Overall avg confidence (all findings): <strong>{Number(s.avg_confidence || 0).toFixed(2)}</strong>
      </p>
    </>
  )
}

function CitationCard({ item }) {
  return (
    <article style={styles.card}>
      <div style={styles.cardHeader}>
        <div>
          <h3 style={styles.cardTitle}>{item.case_name || item.citation_string}</h3>
          <span style={styles.muted}>{item.citation_string}</span>
        </div>
        <StatusBadge value={item.status} />
      </div>
      <p>{item.proposition}</p>
      {item.direct_quote && (
        <div style={styles.panel}>
          <span style={styles.panelLabel}>Direct quote</span>
          <div>{item.direct_quote}</div>
        </div>
      )}
      <ConfidenceBar value={item.confidence} />
      <details style={styles.details}>
        <summary style={styles.summary}>Reasoning</summary>
        <p>{item.reasoning || 'No reasoning provided.'}</p>
        {item.quote_issues && <p><strong>Quote issues:</strong> {item.quote_issues}</p>}
      </details>
    </article>
  )
}

function FactCheckCard({ item }) {
  return (
    <article style={styles.card}>
      <div style={styles.cardHeader}>
        <h3 style={styles.cardTitle}>{item.source_document || 'source document'}</h3>
        <StatusBadge value={item.finding} />
      </div>
      <div style={styles.split}>
        <div style={styles.panel}>
          <span style={styles.panelLabel}>MSJ claim</span>
          <div>{item.claim_in_msj}</div>
        </div>
        <div style={styles.panel}>
          <span style={styles.panelLabel}>Evidence</span>
          <div>{item.evidence || 'No direct evidence quoted.'}</div>
        </div>
      </div>
      <ConfidenceBar value={item.confidence} />
      {item.reasoning && <p>{item.reasoning}</p>}
    </article>
  )
}

function ScoredFindingCard({ item }) {
  return (
    <article style={styles.card}>
      <div style={styles.cardHeader}>
        <div>
          <h3 style={styles.cardTitle}>{item.description}</h3>
          <span style={styles.muted}>{item.finding_id} · {item.type} · {item.severity}</span>
        </div>
        <strong>{formatPercent(item.confidence)}</strong>
      </div>
      <p>{item.reasoning}</p>
    </article>
  )
}

function ReportView({ report }) {
  const citationFindings = useMemo(
    () => [...(report.citation_findings || [])]
      .filter((item) => item.status !== 'supports')
      .sort((a, b) => Number(b.confidence || 0) - Number(a.confidence || 0)),
    [report],
  )
  const factChecks = useMemo(
    () => [...(report.fact_checks || [])].sort((a, b) => Number(b.confidence || 0) - Number(a.confidence || 0)),
    [report],
  )

  return (
    <>
      <SummaryBar report={report} />

      <section style={styles.section}>
        <h2 style={styles.sectionTitle}>Judicial Memo</h2>
        <blockquote style={styles.memo}>{report.judicial_memo}</blockquote>
      </section>

      <section style={styles.section}>
        <h2 style={styles.sectionTitle}>Citation Findings</h2>
        <div style={styles.list}>
          {citationFindings.length
            ? citationFindings.map((item) => <CitationCard key={item.citation_id} item={item} />)
            : <div style={styles.empty}>No citation findings returned.</div>}
        </div>
      </section>

      <section style={styles.section}>
        <h2 style={styles.sectionTitle}>Fact Checks</h2>
        <div style={styles.list}>
          {factChecks.length
            ? factChecks.map((item) => <FactCheckCard key={item.fact_id} item={item} />)
            : <div style={styles.empty}>No fact checks returned.</div>}
        </div>
      </section>

      <section style={styles.section}>
        <h2 style={styles.sectionTitle}>Top Scored Findings</h2>
        <div style={styles.list}>
          {(report.scored_findings || []).length
            ? report.scored_findings.map((item) => <ScoredFindingCard key={item.finding_id} item={item} />)
            : <div style={styles.empty}>No scored findings returned.</div>}
        </div>
      </section>
    </>
  )
}

function isValidReport(value) {
  return Boolean(
    value
    && typeof value === 'object'
    && value.summary
    && Array.isArray(value.citation_findings)
    && Array.isArray(value.fact_checks)
    && Array.isArray(value.scored_findings)
    && typeof value.judicial_memo === 'string',
  )
}

function App() {
  const [report, setReport] = useState(null)
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState(null)

  const runAnalysis = async () => {
    setLoading(true)
    setError(null)
    setReport(null)

    try {
      const apiHost = window.location.hostname || 'localhost'
      const response = await fetch(`http://${apiHost}:8002/analyze`, {
        method: 'POST',
      })

      if (!response.ok) {
        throw new Error(`Server responded with ${response.status}`)
      }

      const data = await response.json()
      if (!isValidReport(data.report)) {
        throw new Error('The API returned an unexpected report shape.')
      }
      setReport(data.report)
    } catch (err) {
      setError(err.message)
    } finally {
      setLoading(false)
    }
  }

  return (
    <main style={styles.page}>
      <div style={styles.shell}>
        <header style={styles.topbar}>
          <div style={styles.titleBlock}>
            <h1 style={styles.title}>BS Detector</h1>
            <p style={styles.subtitle}>Legal brief verification pipeline</p>
          </div>
          <button
            onClick={runAnalysis}
            disabled={loading}
            style={{ ...styles.button, ...(loading ? styles.disabledButton : {}) }}
          >
            {loading ? 'Analyzing...' : 'Run Analysis'}
          </button>
        </header>

        {error && (
          <div style={styles.error}>
            <strong>Error:</strong> {error}
          </div>
        )}

        {loading && <div style={styles.empty}>Running the multi-agent analysis...</div>}

        {report && <ReportView report={report} />}

        {report === null && !loading && !error && (
          <div style={styles.empty}>Run the analysis to review citation issues, factual contradictions, and top scored findings.</div>
        )}
      </div>
    </main>
  )
}

export default App
