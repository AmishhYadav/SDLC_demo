import re

with open('frontend/src/App.jsx', 'r') as f:
    content = f.read()

# 1. Imports
content = content.replace(
    "import { useState, useEffect, useCallback } from 'react'",
    "import { useState, useEffect, useCallback, useRef } from 'react'"
)
content = content.replace(
    "AlertTriangle, Info\n} from 'lucide-react'",
    "AlertTriangle, Info, Palette\n} from 'lucide-react'\nimport mermaid from 'mermaid'\n\nmermaid.initialize({ startOnLoad: false, theme: 'default' })"
)

# 2. State
state_block = """  const [securityScore, setSecurityScore] = useState(null)
  const [securityFindings, setSecurityFindings] = useState([])
  const [designArtifacts, setDesignArtifacts] = useState(null)
  const [generatingArtifacts, setGeneratingArtifacts] = useState(false)
  const [activeTab, setActiveTab] = useState('code')"""

content = content.replace(
    "  const [securityScore, setSecurityScore] = useState(null)\n  const [securityFindings, setSecurityFindings] = useState([])",
    state_block
)

# 3. handleGenerate reset
generate_reset = """    setGeneratedCode(null)
    setApprovalResult(null)
    setSecurityScore(null)
    setSecurityFindings([])
    setDesignArtifacts(null)
    setActiveTab('code')"""

content = content.replace(
    "    setGeneratedCode(null)\n    setApprovalResult(null)\n    setSecurityScore(null)\n    setSecurityFindings([])",
    generate_reset
)

# 4. handleGenerateArtifacts method
artifacts_method = """  const handleGenerateArtifacts = async () => {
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

  return ("""

content = content.replace("  return (", artifacts_method)

# 5. Buttons
actions_block_orig = """              <button
                className="btn btn--primary"
                onClick={handleGenerate}
                disabled={loading || generatingArtifacts}
              >
                <Zap size={16} />
                Generate Code
              </button>"""
              
actions_block_new = """              <button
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
              )}"""

content = content.replace(
    'disabled={loading}\n              >\n                <Zap size={16} />\n                Generate Code\n              </button>',
    'disabled={loading || generatingArtifacts}\n              >\n                <Zap size={16} />\n                Generate Code\n              </button>\n              {generatedCode && !designArtifacts && !approvalResult && (\n                <button\n                  className="btn btn--ghost"\n                  onClick={handleGenerateArtifacts}\n                  disabled={loading || generatingArtifacts}\n                >\n                  <Palette size={16} />\n                  Generate Design\n                </button>\n              )}'
)

# Replace remaining `loading` disables with `loading || generatingArtifacts`
content = content.replace('disabled={loading}', 'disabled={loading || generatingArtifacts}')

# 6. Tab rendering
old_render = """            {/* Generated Code Viewer */}
            {generatedCode && !loading && (
              <div className="code-viewer">
                <div className="code-viewer__label">Generated Code</div>
                <div className="code-viewer__file-path">{filePath}</div>
                <pre className="code-viewer__content">{generatedCode}</pre>
              </div>
            )}

            {/* Security Review Panel */}
            {generatedCode && !loading && securityFindings.length > 0 && (
              <SecurityPanel score={securityScore} findings={securityFindings} />
            )}"""

new_render = """            {/* Tabbed Viewer */}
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
            )}"""

content = content.replace(old_render, new_render)

# Add DesignPanel component at the bottom
design_panel = """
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
"""

content = content + design_panel

with open('frontend/src/App.jsx', 'w') as f:
    f.write(content)
