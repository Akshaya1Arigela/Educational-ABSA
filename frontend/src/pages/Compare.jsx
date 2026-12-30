import { useEffect, useMemo, useState } from 'react';
import api, { errorMessage } from '../api/client';
import { ComparisonRadar } from '../components/Charts';
import Icon from '../components/Icons';

const heatColor = (pct) => {
  // 0 -> red, 50 -> amber, 100 -> green (interpolated)
  const clamped = Math.max(0, Math.min(100, pct));
  let r, g, b;
  if (clamped < 50) {
    const t = clamped / 50;
    r = 239; g = Math.round(68 + (245 - 68) * t); b = Math.round(68 + (11 - 68) * t);
  } else {
    const t = (clamped - 50) / 50;
    r = Math.round(245 - (245 - 22) * t); g = Math.round(158 + (163 - 158) * t); b = 11;
  }
  const alpha = 0.12 + (Math.abs(clamped - 50) / 50) * 0.5;
  return `rgba(${r}, ${g}, ${b}, ${alpha})`;
};

export default function Compare() {
  const [institutions, setInstitutions] = useState([]);
  const [picked, setPicked] = useState([]);
  const [result, setResult] = useState(null);
  const [aspect, setAspect] = useState('');
  const [error, setError] = useState('');
  const [busy, setBusy] = useState(false);
  const [showPicker, setShowPicker] = useState(true);

  useEffect(() => {
    api
      .get('/analysis/institutions', { params: { limit: 120 } })
      .then((res) => setInstitutions(res.data))
      .catch((err) => setError(errorMessage(err)));
  }, []);

  const toggle = (inst) => {
    setError('');
    setPicked((prev) => {
      if (prev.some((p) => p.id === inst.id)) return prev.filter((p) => p.id !== inst.id);
      if (prev.length >= 3) {
        setError('You can compare at most three institutions.');
        return prev;
      }
      return [...prev, inst];
    });
  };

  const run = async () => {
    if (picked.length < 2) {
      setError('Pick at least two institutions.');
      return;
    }
    setBusy(true);
    setError('');
    try {
      const ids = picked.map((p) => p.id).join(',');
      const { data } = await api.get(`/analysis/compare/${ids}`);
      setResult(data);
      setShowPicker(false);
      if (!data.aspects.includes(aspect)) setAspect(data.aspects[0]);
    } catch (err) {
      setResult(null);
      setError(errorMessage(err));
    } finally {
      setBusy(false);
    }
  };

  const radarSeries = useMemo(() => {
    if (!result) return null;
    const map = {};
    result.institutions.forEach((name) => {
      map[name] = {};
      result.data[name].forEach((row) => {
        map[name][row.aspect] = row;
      });
    });
    return map;
  }, [result]);

  const focusRows = useMemo(() => {
    if (!result) return null;
    const idx = result.aspects.indexOf(aspect);
    if (idx < 0) return null;
    return {
      labels: result.institutions,
      rows: result.institutions.map((name) => result.data[name][idx]),
    };
  }, [result, aspect]);

  /** Winner per aspect (highest positive %). */
  const winners = useMemo(() => {
    if (!result) return {};
    const table = {};
    result.aspects.forEach((a) => {
      let best = null;
      result.institutions.forEach((name) => {
        const row = result.data[name][result.aspects.indexOf(a)];
        if (!best || row.positive_pct > best.row.positive_pct) best = { name, row };
      });
      table[a] = best?.name;
    });
    return table;
  }, [result]);

  return (
    <>
      <div className="topbar">
        <div>
          <h1>Compare institutions</h1>
          <p>Put two or three institutions side by side across shared aspects.</p>
        </div>
        <button className="btn" onClick={run} disabled={busy || picked.length < 2}>
          {busy ? <span className="spin" /> : <Icon name="compare" size={16} />}
          {busy ? 'Comparing…' : `Compare ${picked.length || ''}`}
        </button>
      </div>

      {error && <div className="alert error">{error}</div>}

      <div className="card">
        <div className="spread">
          <h2 style={{ margin: 0 }}>
            Choose institutions <span className="hint">{picked.length}/3 selected</span>
          </h2>
          <div className="row">
            {picked.length > 0 && (
              <button className="btn ghost sm" onClick={() => setPicked([])}>
                Clear
              </button>
            )}
            {result && (
              <button className="btn secondary sm" onClick={() => setShowPicker((v) => !v)}>
                {showPicker ? 'Hide picker' : 'Change selection'}
              </button>
            )}
          </div>
        </div>

        {!showPicker && result && (
          <div className="pill-list" style={{ marginTop: 14 }}>
            {picked.map((p) => (
              <span className="pill selected" key={p.id}>
                {p.name}
              </span>
            ))}
          </div>
        )}

        {showPicker && (
          <div className="pill-list" style={{ marginTop: 14 }}>
            {institutions.map((inst) => (
              <button
                key={inst.id}
                className={`pill ${picked.some((p) => p.id === inst.id) ? 'selected' : ''}`}
                onClick={() => toggle(inst)}
              >
                {inst.name}
              </button>
            ))}
          </div>
        )}
      </div>

      {!result && (
        <div className="card">
          <div className="empty">
            <div className="big">⚖️</div>
            Select at least two institutions, then hit <strong>Compare</strong>.
          </div>
        </div>
      )}

      {result && (
        <>
          <div className="card">
            <h2>
              Aspect profile <span className="hint">positive % overlay</span>
            </h2>
            <ComparisonRadar labels={result.institutions} rowsByLabel={radarSeries} />
          </div>

          <div className="card">
            <h2>
              Sentiment heatmap <span className="hint">positive % per aspect</span>
            </h2>
            <div className="table-scroll">
              <table className="heat">
                <thead>
                  <tr>
                    <th style={{ textAlign: 'left' }}>Aspect</th>
                    {result.institutions.map((n) => (
                      <th key={n}>{n}</th>
                    ))}
                    <th>Leader</th>
                  </tr>
                </thead>
                <tbody>
                  {result.aspects.map((a, idx) => (
                    <tr key={a}>
                      <td className="aspect">{a}</td>
                      {result.institutions.map((n) => {
                        const row = result.data[n][idx];
                        return (
                          <td
                            key={n}
                            className="cell"
                            style={{
                              background: heatColor(row.positive_pct),
                              color: '#1d2438',
                            }}
                            title={`${n} · ${a}: ${row.total} reviews`}
                          >
                            {row.positive_pct}%
                            <div style={{ fontSize: 11, fontWeight: 500, color: '#5b6480' }}>
                              n={row.total}
                            </div>
                          </td>
                        );
                      })}
                      <td style={{ textAlign: 'center' }}>
                        <span className="winner" title={winners[a]}>
                          🏆 {winners[a]}
                        </span>
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </div>

          <div className="card">
            <h2>Focus on an aspect</h2>
            <div className="pill-list">
              {result.aspects.map((a) => (
                <button
                  key={a}
                  className={`pill ${aspect === a ? 'selected' : ''}`}
                  onClick={() => setAspect(a)}
                >
                  {a}
                </button>
              ))}
            </div>

            {focusRows && (
              <div className="table-scroll" style={{ marginTop: 16 }}>
                <table>
                  <thead>
                    <tr>
                      <th>Institution</th>
                      <th className="num">Reviews</th>
                      <th className="num">Positive %</th>
                      <th className="num">Negative %</th>
                      <th className="num">Neutral %</th>
                      <th>Distribution</th>
                      <th>Dominant</th>
                    </tr>
                  </thead>
                  <tbody>
                    {focusRows.rows.map((row, i) => (
                      <tr key={focusRows.labels[i]}>
                        <td>
                          <strong>{focusRows.labels[i]}</strong>
                        </td>
                        <td className="num">{row.total}</td>
                        <td className="num" style={{ color: 'var(--pos)' }}>{row.positive_pct}</td>
                        <td className="num" style={{ color: 'var(--neg)' }}>{row.negative_pct}</td>
                        <td className="num">{row.neutral_pct}</td>
                        <td style={{ width: '28%' }}>
                          <div className="bar-track">
                            <div className="p" style={{ width: `${row.positive_pct}%` }} />
                            <div className="n" style={{ width: `${row.negative_pct}%` }} />
                            <div className="u" style={{ width: `${row.neutral_pct}%` }} />
                          </div>
                        </td>
                        <td>
                          <span className={`badge ${row.dominant}`}>{row.dominant}</span>
                        </td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            )}
          </div>
        </>
      )}
    </>
  );
}
