import { useState } from 'react'

const TONES = ['calm', 'energetic', 'reflective', 'practical']
const MODES = [
  { value: 'personalized', label: 'Personalized (BM25 + Preferences)' },
  { value: 'baseline', label: 'Baseline (BM25 only)' },
]

export default function QueryForm({ traditions, themes, onSubmit, loading }) {
  const [query, setQuery] = useState('')
  const [tradition, setTradition] = useState('')
  const [selectedThemes, setSelectedThemes] = useState([])
  const [tone, setTone] = useState('calm')
  const [mode, setMode] = useState('personalized')

  function toggleTheme(t) {
    setSelectedThemes(prev =>
      prev.includes(t) ? prev.filter(x => x !== t) : [...prev, t]
    )
  }

  function handleSubmit(e) {
    e.preventDefault()
    if (!query.trim()) return
    onSubmit({ query, tradition: tradition || null, themes: selectedThemes, tone, mode })
  }

  return (
    <form onSubmit={handleSubmit}>
      <div className="card">
        <h2 className="card-title"><span className="icon">✦</span>Your Question</h2>

        <div className="form-group">
          <label>Personal question or challenge</label>
          <textarea
            value={query}
            onChange={e => setQuery(e.target.value)}
            placeholder="e.g. I want to overcome fear and develop confidence..."
            required
          />
        </div>

        <div className="form-row">
          <div className="form-group">
            <label>Philosophical tradition</label>
            <select value={tradition} onChange={e => setTradition(e.target.value)}>
              <option value="">— Any tradition —</option>
              {traditions.map(t => <option key={t}>{t}</option>)}
            </select>
          </div>

          <div className="form-group">
            <label>Tone</label>
            <select value={tone} onChange={e => setTone(e.target.value)}>
              {TONES.map(t => <option key={t}>{t}</option>)}
            </select>
          </div>
        </div>

        <div className="form-group">
          <label>Themes <span style={{ fontWeight: 400, textTransform: 'none', letterSpacing: 0 }}>(select any that apply)</span></label>
          <div className="chip-group">
            {themes.map(t => (
              <span
                key={t}
                className={`chip ${selectedThemes.includes(t) ? 'selected' : ''}`}
                onClick={() => toggleTheme(t)}
              >
                {t}
              </span>
            ))}
          </div>
        </div>

        <div className="form-group">
          <label>Retrieval mode</label>
          <select value={mode} onChange={e => setMode(e.target.value)}>
            {MODES.map(m => <option key={m.value} value={m.value}>{m.label}</option>)}
          </select>
          <p className="select-hint">
            Personalized mode applies tradition & theme preference bonuses on top of BM25 scores.
          </p>
        </div>

        <button className="btn-primary" type="submit" disabled={loading}>
          {loading ? <><span className="spinner" /> Generating…</> : '✦ Generate Guidance'}
        </button>
      </div>
    </form>
  )
}
