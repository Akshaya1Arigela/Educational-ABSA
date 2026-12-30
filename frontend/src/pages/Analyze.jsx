import { useState } from 'react';
import api, { errorMessage } from '../api/client';
import Icon from '../components/Icons';

const SAMPLES = [
  'The faculty are supportive and explain concepts clearly, but the hostel rooms need maintenance.',
  'Placements are good across several departments though the fee structure feels high.',
  'Average infrastructure with a lively campus life and a decent canteen and frequent buses.',
];

const CONFIDENCE_COLOR = (s) =>
  s === 'Positive' ? 'var(--pos)' : s === 'Negative' ? 'var(--neg)' : 'var(--neu)';

export default function Analyze() {
  const [text, setText] = useState('');
  const [result, setResult] = useState(null);
  const [error, setError] = useState('');
  const [busy, setBusy] = useState(false);

  const predict = async (e) => {
    e?.preventDefault();
    if (text.trim().length < 3) return;
    setBusy(true);
    setError('');
    try {
      let data;
      try {
        ({ data } = await api.post('/reviews/submit', { text }));
      } catch (err) {
        if ([401, 503].includes(err.response?.status)) {
          ({ data } = await api.post('/reviews/predict', { text }));
        } else {
          throw err;
        }
      }
      setResult(data);
    } catch (err) {
      setResult(null);
      setError(errorMessage(err));
    } finally {
      setBusy(false);
    }
  };

  const counts = result
    ? result.predictions.reduce(
        (acc, p) => ({ ...acc, [p.sentiment]: (acc[p.sentiment] || 0) + 1 }),
        {}
      )
    : {};

  return (
    <>
      <div className="topbar">
        <div>
          <h1>Analyse a review</h1>
          <p>Paste any student review — EduConnect detects aspects and their sentiment.</p>
        </div>
        {result && (
          <span className="chip">
            <Icon name="sparkles" size={15} /> model · {result.model}
          </span>
        )}
      </div>

      <div className="grid cols-2">
        <form className="card" onSubmit={predict}>
          <h2>Free-text review</h2>
          <textarea
            value={text}
            onChange={(e) => setText(e.target.value)}
            placeholder="e.g. The professors are approachable and the labs are well equipped, but bus frequency is poor during peak hours."
          />
          <div className="row" style={{ justifyContent: 'space-between', marginTop: 12 }}>
            <span className="muted">{text.trim().length} characters</span>
            <button className="btn" disabled={busy || text.trim().length < 3}>
              {busy ? <span className="spin" /> : <Icon name="sparkles" size={16} />}
              {busy ? 'Predicting…' : 'Predict sentiment'}
            </button>
          </div>

          <div className="pill-list" style={{ marginTop: 16 }}>
            {SAMPLES.map((s, i) => (
              <button key={i} type="button" className="pill" onClick={() => setText(s)}>
                Sample {i + 1}
              </button>
            ))}
          </div>

          {error && <div className="alert error">{error}</div>}
        </form>

        <div className="card">
          <h2>
            Aspect predictions
            {result && (
              <span className="hint">
                {counts.Positive || 0} 👍 · {counts.Negative || 0} 👎 · {counts.Neutral || 0} 😐
              </span>
            )}
          </h2>

          {!result && (
            <div className="empty">
              <div className="big">🔍</div>
              Submit a review to see aspect-level predictions here.
            </div>
          )}

          {result && (
            <div className="grid" style={{ gap: 12 }}>
              {result.predictions.map((p) => (
                <div
                  key={p.aspect}
                  style={{
                    border: '1px solid var(--line)',
                    borderRadius: 14,
                    padding: '14px 16px',
                    background: '#fbfcff',
                  }}
                >
                  <div className="spread">
                    <strong>{p.aspect}</strong>
                    <span className={`badge ${p.sentiment}`}>{p.sentiment}</span>
                  </div>
                  <div
                    className="row"
                    style={{ justifyContent: 'space-between', margin: '10px 0 6px' }}
                  >
                    <span className="muted">confidence</span>
                    <span style={{ fontWeight: 700, color: CONFIDENCE_COLOR(p.sentiment) }}>
                      {(p.confidence * 100).toFixed(0)}%
                    </span>
                  </div>
                  <div className="meter">
                    <span
                      style={{
                        width: `${p.confidence * 100}%`,
                        background: CONFIDENCE_COLOR(p.sentiment),
                      }}
                    />
                  </div>
                  {(p.matched_terms || []).length > 0 && (
                    <div className="pill-list" style={{ marginTop: 10 }}>
                      {p.matched_terms.map((t) => (
                        <span className="chip" key={t}>
                          {t}
                        </span>
                      ))}
                    </div>
                  )}
                </div>
              ))}
            </div>
          )}
        </div>
      </div>
    </>
  );
}
