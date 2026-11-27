export default function ResultPanel({ result }) {
  const { generation_mode, explanation, practice_steps, retrieved, scores } = result

  return (
    <div className="result-section">

      {/* ── Explanation ─────────────────────────────────────── */}
      <div className="card">
        <h2 className="card-title"><span className="icon">🧠</span>Philosophical Guidance</h2>
        <div className="gen-mode-pill">⚙ {generation_mode}</div>
        <p className="explanation-text">{explanation}</p>
      </div>

      {/* ── Practice Steps ──────────────────────────────────── */}
      {practice_steps && practice_steps.length > 0 && (
        <div className="card">
          <h2 className="card-title"><span className="icon">🌱</span>Practical Reflection Steps</h2>
          <div className="steps-grid">
            {practice_steps.map((step, i) => (
              <div key={i} className="step-card">
                <div className="step-num">Step {i + 1}</div>
                <div className="step-title">{step.title}</div>
                <div className="step-expl">{step.explanation}</div>
                <div className="step-instr">{step.instruction}</div>
              </div>
            ))}
          </div>
        </div>
      )}

      {/* ── Sources ─────────────────────────────────────────── */}
      {retrieved && retrieved.length > 0 && (
        <div className="card">
          <h2 className="card-title"><span className="icon">📚</span>Retrieved Philosophical Sources</h2>
          <div className="sources-list">
            {retrieved.map((rec, i) => (
              <div key={i} className="source-item">
                <div className="source-tradition-badge">{rec.tradition}</div>
                <div className="source-body">
                  <div className="source-thinker">{rec.thinker} · {rec.source}</div>
                  <div className="source-concept">{rec.concept}</div>
                  <div className="source-summary">{rec.summary}</div>
                </div>
              </div>
            ))}
          </div>
        </div>
      )}

      {/* ── Scoring Details ──────────────────────────────────── */}
      {scores && scores.length > 0 && (
        <div className="card">
          <h2 className="card-title"><span className="icon">📊</span>Retrieval Score Details</h2>
          <div style={{ overflowX: 'auto' }}>
            <table className="score-table">
              <thead>
                <tr>
                  <th>ID</th>
                  <th>BM25</th>
                  <th>Trad. Bonus</th>
                  <th>Theme Bonus</th>
                  <th>Final Score</th>
                  <th>Trad. Match</th>
                  <th>Theme Hits</th>
                </tr>
              </thead>
              <tbody>
                {scores.map((s, i) => (
                  <tr key={i}>
                    <td>{s.doc_id}</td>
                    <td>{s.bm25_score.toFixed(3)}</td>
                    <td>{s.tradition_bonus.toFixed(1)}</td>
                    <td>{s.theme_bonus.toFixed(2)}</td>
                    <td><strong>{s.final_score.toFixed(3)}</strong></td>
                    <td className={s.tradition_match ? 'score-match' : 'score-miss'}>
                      {s.tradition_match ? '✔' : '—'}
                    </td>
                    <td>{s.theme_match_count}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
          <p className="select-hint" style={{ marginTop: 10 }}>
            Final Score = BM25 Score + Tradition Bonus + Theme Bonus
          </p>
        </div>
      )}

    </div>
  )
}
