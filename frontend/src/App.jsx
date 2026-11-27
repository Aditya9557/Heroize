import { useState, useEffect } from 'react'
import QueryForm from './components/QueryForm.jsx'
import ResultPanel from './components/ResultPanel.jsx'

const API = '/api'

export default function App() {
  const [traditions, setTraditions] = useState([])
  const [themes, setThemes] = useState([])
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState(null)
  const [result, setResult] = useState(null)

  useEffect(() => {
    fetch(`${API}/traditions`).then(r => r.json()).then(setTraditions).catch(() => {})
    fetch(`${API}/themes`).then(r => r.json()).then(setThemes).catch(() => {})
  }, [])

  async function handleSubmit(formData) {
    setLoading(true)
    setError(null)
    setResult(null)
    try {
      const res = await fetch(`${API}/generate`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(formData),
      })
      const data = await res.json()
      if (!res.ok) throw new Error(data.detail || 'Server error')
      setResult(data)
    } catch (e) {
      setError(e.message)
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="app-wrapper">
      <header className="hero-header">
        <div className="badge">CA‑2 Research Project</div>
        <h1>Hero<span>ize</span></h1>
        <p>Personalized philosophical guidance powered by preference‑aware BM25 retrieval</p>
      </header>

      <main>
        <QueryForm
          traditions={traditions}
          themes={themes}
          onSubmit={handleSubmit}
          loading={loading}
        />

        {error && <div className="card error-box">⚠ {error}</div>}
        {result && <ResultPanel result={result} />}
      </main>

      <footer>
        Heroize · Preference‑Aware Philosophical Guidance System · CA‑2 Submission
      </footer>
    </div>
  )
}
