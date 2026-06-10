import { useState, useEffect, useCallback, useRef } from 'react'
import {
  Zap, Code2, Shield, FileText, CheckCircle2,
  XCircle, Clock, GitPullRequest, ExternalLink,
  BookOpen, ChevronRight, AlertTriangle, Info, Palette
} from 'lucide-react'
import mermaid from 'mermaid'

mermaid.initialize({ startOnLoad: false, theme: 'default' })
import './index.css'

const API_BASE = '/api'

export default function App() {
  const [stories, setStories] = useState([])
  const [selectedStory, setSelectedStory] = useState(null)
  const [generatedCode, setGeneratedCode] = useState(null)
  const [filePath, setFilePath] = useState('')
  const [runId, setRunId] = useState(null)
  const [approvalResult, setApprovalResult] = useState(null)
  const [metrics, setMetrics] = useState(null)
  const [runs, setRuns] = useState([])
  const [loading, setLoading] = useState(false)
  const [loadingAction, setLoadingAction] = useState('')
  const [securityScore, setSecurityScore] = useState(null)
  const [securityFindings, setSecurityFindings] = useState([])
  const [designArtifacts, setDesignArtifacts] = useState(null)
  const [generatingArtifacts, setGeneratingArtifacts] = useState(false)
  const [activeTab, setActiveTab] = useState('code')

  const fetchStories = useCallback(async () => {
    const res = await fetch(`${API_BASE}/stories/`)
    const data = await res.json()
    setStories(data)
  }, [])

  const fetchMetrics = useCallback(async () => {
    const res = await fetch(`${API_BASE}/dashboard/metrics`)
    const data = await res.json()
    setMetrics(data)
  }, [])

  const fetchRuns = useCallback(async () => {
    const res = await fetch(`${API_BASE}/generate/runs`)
    const data = await res.json()
    setRuns(data)
  }, [])

  useEffect(() => {
    fetchStories()
    fetchMetrics()
    fetchRuns()
  }, [fetchStories, fetchMetrics, fetchRuns])

  const handleGenerate = async () => {
    if (!selectedStory) return
    setLoading(true)
    setLoadingAction('Generating code with AI...')
    setGeneratedCode(null)
    setApprovalResult(null)
    setSecurityScore(null)
    setSecurityFindings([])
    setDesignArtifacts(null)
    setActiveTab('code')

    try {
      const res = await fetch(`${API_BASE}/generate/`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          story_id: selectedStory.id,
          story_title: selectedStory.title,
          story_description: selectedStory.description,
        }),
      })
      const data = await res.json()
      setGeneratedCode(data.generated_code)
      setFilePath(data.file_path)
      setRunId(data.run_id)
      setSecurityScore(data.security_score)
      setSecurityFindings(data.security_findings || [])
      fetchMetrics()
      fetchRuns()
    } catch (err) {
      console.error('Generation failed:', err)
    } finally {
      setLoading(false)
    }
  }

  const handleApproval = async (action) => {
    if (!runId) return
    setLoading(true)
    setLoadingAction(action === 'approve' ? 'Creating Draft PR...' : 'Rejecting code...')

    try {
      const res = await fetch(`${API_BASE}/generate/approve`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ run_id: runId, action }),
      })
      const data = await res.json()
      setApprovalResult(data)
      fetchMetrics()
      fetchRuns()
    } catch (err) {
      console.error('Approval failed:', err)
    } finally {
      setLoading(false)
    }
  }

  const handleGenerateArtifacts = async () => {
    if (!runId) return
    setGeneratingArtifacts(true)
    setLoadingAction('Generating design artifacts...')
    try {
      const res = await fetch(`${API_BASE}/generate/artifacts`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ run_id: runId }),
      })
      const data = await res.json()
      setDesignArtifacts(data.artifacts)
      setActiveTab('design')
      fetchMetrics()
      fetchRuns()
    } catch (err) {
      console.error('Artifact generation failed:', err)
    } finally {
      setGeneratingArtifacts(false)
    }
  }

  return (
    <div className="app-layout">
      {/* Header */}
      <header className="app-header">
        <div className="app-header__brand">
          <div className="app-header__logo">
            <Zap size={18} />
          </div>
          <span className="app-header__title">AI Engineering Pilot</span>
          <span className="app-header__subtitle">Agentic SDLC Demo</span>
        </div>
        <div className="app-header__badge">
          <span className="app-header__badge-dot" />
          Mock Mode Active
        </div>
      </header>

      {/* Sidebar */}
      <aside className="sidebar">
        <div className="sidebar__header">
          <span className="sidebar__title">Sprint Stories</span>
          <span className="sidebar__count">{stories.length}</span>
        </div>
        {stories.map((story) => (
          <div
            key={story.id}
            className={`story-card ${selectedStory?.id === story.id ? 'story-card--selected' : ''}`}
            onClick={() => {
              setSelectedStory(story)
              setGeneratedCode(null)
              setApprovalResult(null)
            }}
          >
            <div className="story-card__id">#{story.id}</div>
            <div className="story-card__title">{story.title}</div>
            <div className="story-card__meta">
              {story.assigned_to && <span>{story.assigned_to}</span>}
              {story.story_points && (
                <span className="story-card__points">
                  {story.story_points} pts
                </span>
              )}
            </div>
          </div>
        ))}
      </aside>

      {/* Main Content */}
      <main className="main-content">
        {/* Dashboard Metrics */}
        {metrics && (
          <div className="metrics-grid">
            <MetricCard
              icon={<BookOpen size={18} />}
              iconColor="blue"
              value={metrics.stories_processed}
              label="Stories Processed"
            />
            <MetricCard
              icon={<Code2 size={18} />}
              iconColor="green"
              value={metrics.code_generated}
              label="Code Generated"
            />
            <MetricCard
              icon={<Shield size={18} />}
              iconColor="red"
              value={metrics.vulnerabilities_detected}
              label="Vulnerabilities"
            />
            <MetricCard
              icon={<FileText size={18} />}
              iconColor="purple"
              value={metrics.designs_generated}
              label="Designs Generated"
            />
            <MetricCard
              icon={<CheckCircle2 size={18} />}
              iconColor="green"
              value={metrics.approved}
              label="Approved"
            />
            <MetricCard
              icon={<Clock size={18} />}
              iconColor="amber"
              value={metrics.pending}
              label="Pending"
            />
          </div>
        )}

        {/* Story Detail / Empty State */}
        {!selectedStory ? (
          <div className="empty-state">
            <div className="empty-state__icon">
              <BookOpen size={28} />
            </div>
            <div className="empty-state__title">No User Story Selected</div>
            <div className="empty-state__description">
              Select an Azure DevOps user story from the sidebar to begin generating code.
            </div>
          </div>
        ) : (
          <div className="story-detail">
            <div className="story-detail__header">
              <div className="story-detail__id">Story #{selectedStory.id}</div>
              <div className="story-detail__title">{selectedStory.title}</div>
              <div className="story-detail__description">
                {selectedStory.description}
              </div>
            </div>

            <div className="story-detail__actions">
              <button
                className="btn btn--primary"
                onClick={handleGenerate}
                disabled={loading || generatingArtifacts}
              >
                <Zap size={16} />
                Generate Code
              </button>
              {generatedCode && !designArtifacts && !approvalResult && (
                <button
                  className="btn btn--ghost"
                  onClick={handleGenerateArtifacts}
                  disabled={loading || generatingArtifacts}
                >
                  <Palette size={16} />
                  Generate Design
                </button>
              )}
              {generatedCode && !approvalResult && (
                <>
                  {securityFindings.some(f => f.severity === 'high') && (
                    <div className="soft-block-warning">
                      <AlertTriangle size={16} />
                      <span>High-severity issues detected — review findings before approving.</span>
                    </div>
                  )}
                  <button
                    className="btn btn--success"
                    onClick={() => handleApproval('approve')}
                    disabled={loading || generatingArtifacts}
                  >
                    <GitPullRequest size={16} />
                    Approve &amp; Create Draft PR
                  </button>
                  <button
                    className="btn btn--danger"
                    onClick={() => handleApproval('reject')}
                    disabled={loading || generatingArtifacts}
                  >
                    <XCircle size={16} />
                    Reject Code
                  </button>
                </>
              )}
            </div>

            {/* Loading State */}
            {loading && (
              <div className="spinner">
                <div className="spinner__ring" />
                <div className="spinner__text">{loadingAction}</div>
              </div>
            )}

            {/* Tabbed Viewer */}
            {generatedCode && !loading && !generatingArtifacts && (
              <div className="tabs-container">
                <div className="tabs-header">
                  <button 
                    className={`tab-btn ${activeTab === 'code' ? 'active' : ''}`}
                    onClick={() => setActiveTab('code')}
                  >
                    <Code2 size={14} /> Implementation
                  </button>
                  {securityFindings.length > 0 && (
                    <button 
                      className={`tab-btn ${activeTab === 'security' ? 'active' : ''}`}
                      onClick={() => setActiveTab('security')}
                    >
                      <Shield size={14} /> Security Review
                    </button>
                  )}
                  {designArtifacts && (
                    <button 
                      className={`tab-btn ${activeTab === 'design' ? 'active' : ''}`}
                      onClick={() => setActiveTab('design')}
                    >
                      <Palette size={14} /> Design Artifacts
                    </button>
                  )}
                </div>

                <div className="tab-content">
                  {activeTab === 'code' && (
                    <div className="code-viewer">
                      <div className="code-viewer__file-path">{filePath}</div>
                      <pre className="code-viewer__content">{generatedCode}</pre>
                    </div>
                  )}

                  {activeTab === 'security' && securityFindings.length > 0 && (
                    <SecurityPanel score={securityScore} findings={securityFindings} />
                  )}

                  {activeTab === 'design' && designArtifacts && (
                    <DesignPanel artifacts={designArtifacts} />
                  )}
                </div>
              </div>
            )}

            {/* Approval Result */}
            {approvalResult && (
              <div className="approval-result">
                {approvalResult.status === 'approved' ? (
                  <>
                    <div className="approval-result__icon approval-result__icon--approved">
                      <CheckCircle2 size={20} />
                    </div>
                    <div>
                      <div style={{ fontWeight: 600, marginBottom: 4 }}>
                        Draft PR Created
                      </div>
                      <div style={{ display: 'flex', alignItems: 'center', gap: 4 }}>
                        <span className="status-badge status-badge--approved">
                          {approvalResult.github_branch}
                        </span>
                        <a
                          href={approvalResult.github_pr_url}
                          target="_blank"
                          rel="noopener noreferrer"
                          className="approval-result__link"
                        >
                          View PR <ExternalLink size={12} />
                        </a>
                      </div>
                    </div>
                  </>
                ) : (
                  <>
                    <div className="approval-result__icon approval-result__icon--rejected">
                      <XCircle size={20} />
                    </div>
                    <div>
                      <div style={{ fontWeight: 600 }}>Code Rejected</div>
                      <div style={{ color: 'var(--color-text-secondary)', fontSize: 14 }}>
                        The generated code has been discarded.
                      </div>
                    </div>
                  </>
                )}
              </div>
            )}
          </div>
        )}

        {/* Pipeline Runs */}
        {runs.length > 0 && (
          <div className="runs-section">
            <div className="runs-section__title">Recent Pipeline Runs</div>
            <table className="runs-table">
              <thead>
                <tr>
                  <th>Story</th>
                  <th>Status</th>
                  <th>Branch</th>
                  <th>Created</th>
                </tr>
              </thead>
              <tbody>
                {runs.map((run) => (
                  <tr key={run.id}>
                    <td>
                      <span style={{ fontWeight: 500 }}>#{run.ado_story_id}</span>{' '}
                      {run.ado_story_title}
                    </td>
                    <td>
                      <span className={`status-badge status-badge--${run.approval_status}`}>
                        {run.approval_status}
                      </span>
                    </td>
                    <td style={{ fontFamily: 'monospace', fontSize: 12 }}>
                      {run.github_branch || '—'}
                    </td>
                    <td style={{ color: 'var(--color-text-muted)', fontSize: 12 }}>
                      {run.created_at ? new Date(run.created_at).toLocaleString() : '—'}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </main>
    </div>
  )
}

function MetricCard({ icon, iconColor, value, label }) {
  const handleGenerateArtifacts = async () => {
    if (!runId) return
    setGeneratingArtifacts(true)
    setLoadingAction('Generating design artifacts...')
    try {
      const res = await fetch(`${API_BASE}/generate/artifacts`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ run_id: runId }),
      })
      const data = await res.json()
      setDesignArtifacts(data.artifacts)
      setActiveTab('design')
      fetchMetrics()
      fetchRuns()
    } catch (err) {
      console.error('Artifact generation failed:', err)
    } finally {
      setGeneratingArtifacts(false)
    }
  }

  return (
    <div className="metric-card">
      <div className={`metric-card__icon metric-card__icon--${iconColor}`}>
        {icon}
      </div>
      <div className="metric-card__value">{value}</div>
      <div className="metric-card__label">{label}</div>
    </div>
  )
}

const SEVERITY_CONFIG = {
  high:   { icon: AlertTriangle, color: 'var(--color-danger)',  bg: 'rgba(239, 68, 68, 0.08)' },
  medium: { icon: Shield,        color: 'var(--color-warning)', bg: 'rgba(245, 158, 11, 0.08)' },
  low:    { icon: Info,           color: 'var(--color-info)',    bg: 'rgba(59, 130, 246, 0.08)' },
}

function SecurityPanel({ score, findings }) {
  const highCount = findings.filter(f => f.severity === 'high').length
  const mediumCount = findings.filter(f => f.severity === 'medium').length
  const lowCount = findings.filter(f => f.severity === 'low').length

  const handleGenerateArtifacts = async () => {
    if (!runId) return
    setGeneratingArtifacts(true)
    setLoadingAction('Generating design artifacts...')
    try {
      const res = await fetch(`${API_BASE}/generate/artifacts`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ run_id: runId }),
      })
      const data = await res.json()
      setDesignArtifacts(data.artifacts)
      setActiveTab('design')
      fetchMetrics()
      fetchRuns()
    } catch (err) {
      console.error('Artifact generation failed:', err)
    } finally {
      setGeneratingArtifacts(false)
    }
  }

  return (
    <div className="security-panel">
      <div className="security-panel__header">
        <div className="security-panel__title">
          <Shield size={18} />
          Security Review
        </div>
        <div className="security-panel__score">
          <span className="security-panel__score-value">{score?.toFixed(1) ?? '—'}</span>
          <span className="security-panel__score-label">/ 10</span>
        </div>
      </div>

      <div className="security-panel__summary">
        {highCount > 0 && <span className="security-badge security-badge--high">{highCount} High</span>}
        {mediumCount > 0 && <span className="security-badge security-badge--medium">{mediumCount} Medium</span>}
        {lowCount > 0 && <span className="security-badge security-badge--low">{lowCount} Low</span>}
      </div>

      <div className="security-panel__findings">
        {findings.map((finding, i) => {
          const config = SEVERITY_CONFIG[finding.severity] || SEVERITY_CONFIG.low
          const Icon = config.icon
          const handleGenerateArtifacts = async () => {
    if (!runId) return
    setGeneratingArtifacts(true)
    setLoadingAction('Generating design artifacts...')
    try {
      const res = await fetch(`${API_BASE}/generate/artifacts`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ run_id: runId }),
      })
      const data = await res.json()
      setDesignArtifacts(data.artifacts)
      setActiveTab('design')
      fetchMetrics()
      fetchRuns()
    } catch (err) {
      console.error('Artifact generation failed:', err)
    } finally {
      setGeneratingArtifacts(false)
    }
  }

  return (
            <div
              key={i}
              className="security-finding"
              style={{ borderLeftColor: config.color, background: config.bg }}
            >
              <div className="security-finding__header">
                <Icon size={14} style={{ color: config.color, flexShrink: 0 }} />
                <span className="security-finding__type">{finding.type.replace('_', ' ')}</span>
                {finding.line && (
                  <span className="security-finding__line">Line {finding.line}</span>
                )}
              </div>
              <div className="security-finding__message">{finding.message}</div>
              {finding.remediation && (
                <div className="security-finding__remediation">
                  <strong>Fix:</strong> {finding.remediation}
                </div>
              )}
            </div>
          )
        })}
      </div>
    </div>
  )
}

function DesignPanel({ artifacts }) {
  const mermaidRef = useRef(null)

  useEffect(() => {
    if (artifacts?.mermaid && mermaidRef.current) {
      mermaidRef.current.innerHTML = ''
      mermaid.render('mermaid-svg', artifacts.mermaid).then((result) => {
        mermaidRef.current.innerHTML = result.svg
      }).catch((e) => {
        mermaidRef.current.innerHTML = `<div class="error-text">Failed to render diagram: ${e.message}</div>`
      })
    }
  }, [artifacts?.mermaid])

  return (
    <div className="design-panel">
      <div className="design-section">
        <h3 className="design-section__title">Architecture Flow (Mermaid)</h3>
        <div className="mermaid-container" ref={mermaidRef}></div>
      </div>
      
      <div className="design-section">
        <h3 className="design-section__title">Low Level Design</h3>
        <pre className="design-section__content">{artifacts.lld}</pre>
      </div>

      <div className="design-section">
        <h3 className="design-section__title">OpenAPI Specification</h3>
        <pre className="design-section__content">{artifacts.openapi}</pre>
      </div>
    </div>
  )
}
