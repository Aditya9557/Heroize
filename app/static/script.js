document.addEventListener('DOMContentLoaded', async () => {
    const traditionSelect = document.getElementById('tradition');
    const themesSelect = document.getElementById('themes');
    const generateBtn = document.getElementById('generateBtn');
    const resultSection = document.getElementById('resultSection');
    const explanationEl = document.getElementById('explanation');
    const stepsEl = document.getElementById('steps');
    const sourcesEl = document.getElementById('sources');
    const scoresEl = document.getElementById('scores');

    // Load traditions
    const tradResp = await fetch('/traditions');
    const traditions = await tradResp.json();
    traditions.forEach(t => {
        const opt = document.createElement('option');
        opt.value = t;
        opt.textContent = t;
        traditionSelect.appendChild(opt);
    });
    // Load themes from dataset info (could also be derived client‑side)
    const infoResp = await fetch('/dataset/info');
    const info = await infoResp.json();
    // For simplicity, we extract themes from the knowledge file via a new endpoint.
    // Here we request the full dataset directly.
    const dataResp = await fetch('/static/placeholder'); // placeholder to keep fetch chain, will be replaced later
    // Instead we fetch all docs via retrieve with empty query (will error). So we hardcode themes list.
    const allThemes = [
        "Fear", "Courage", "Discipline", "Self-Control", "Awareness", "Attachment",
        "Anger", "Relationships", "Purpose", "Acceptance", "Social Responsibility"
    ];
    allThemes.forEach(th => {
        const opt = document.createElement('option');
        opt.value = th;
        opt.textContent = th;
        themesSelect.appendChild(opt);
    });

    generateBtn.addEventListener('click', async () => {
        const query = document.getElementById('query').value.trim();
        const tradition = traditionSelect.value || null;
        const selectedThemes = Array.from(themesSelect.selectedOptions).map(o => o.value);
        const tone = document.getElementById('tone').value;
        const mode = document.getElementById('mode').value;
        if (!query) {
            alert('Please enter a question or goal.');
            return;
        }
        const payload = { query, tradition, themes: selectedThemes, tone, mode };
        const resp = await fetch('/generate', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(payload),
        });
        if (!resp.ok) {
            const err = await resp.json();
            alert('Error: ' + err.detail);
            return;
        }
        const data = await resp.json();
        explanationEl.textContent = data.explanation;
        stepsEl.textContent = JSON.stringify(data.practice_steps, null, 2);
        sourcesEl.textContent = JSON.stringify(data.retrieved.map(r => ({id: r.id, source: r.source, summary: r.summary})), null, 2);
        scoresEl.textContent = JSON.stringify(data.scores, null, 2);
        resultSection.style.display = 'block';
    });
});
