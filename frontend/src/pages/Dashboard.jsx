import { useEffect, useMemo, useState } from 'react';
import api, { errorMessage } from '../api/client';
import AspectTable, { scoreOf } from '../components/AspectTable';
import { AspectRadar, AspectStackedBar, OverallDonut } from '../components/Charts';
import Icon from '../components/Icons';

const SENTIMENTS = ['Positive', 'Negative', 'Neutral'];

export default function Dashboard() {
  const [query, setQuery] = useState('');
  const [open, setOpen] = useState(false);
  const [institutions, setInstitutions] = useState([]);
  const [selected, setSelected] = useState(null);
  const [analysis, setAnalysis] = useState(null);
  const [error, setError] = useState('');
  const [loading, setLoading] = useState(false);

  useEffect(() => {
    api
      .get('/analysis/institutions', { params: { limit: 200 } })
      .then((res) => setInstitutions(res.data))
      .catch((err) => setError(errorMessage(err)));
  }, []);

  const filtered = useMemo(() => {
    const q = query.trim().toLowerCase();
    if (!q) return institutions.slice(0, 8);
    return institutions
      .filter(
        (i) =>
          i.name.toLowerCase().includes(q) || i.id.toLowerCase().includes(q)
      )
      .slice(0, 8);
  }, [query, institutions]);

  const select = async (inst) => {
    setOpen(false);
    setQuery(inst.name);
    setSelected(inst);
    setLoading(true);
    setError('');
    try {
      const { data } = await api.get(`/analysis/${inst.id}`);
      setAnalysis(data);
    } catch (err) {
      setAnalysis(null);
      setError(errorMessage(err));
    } finally {
      setLoading(false);
    }
  };

  const overallScore = analysis?.overall ? scoreOf(analysis.overall) : 0;

  return (
    <>
      <div className="topbar">
        <div>
          <h1>Institution analysis</h1>
          <p>Search an institution to inspect aspect-wise sentiment in depth.</p>
        </div>
        <span className="chip">
          <Icon name="building" size={15} /> {institutions.length} institutions
        </span>
      </div>

      {error && <div className="alert error">{error}</div>}

      <div className="card">
        <h2>
          Select an institution <span className="hint">type a name or id, e.g. I057</span>
        </h2>
        <div className="search-box">
          <Icon name="search" />
          <input
            placeholder="Search institutions…"
            value={query}
            onFocus={() => setOpen(true)}
            onChange={(e) => {
              setQuery(e.target.value);
              setOpen(true);
            }}
          />
          {open && filtered.length > 0 && (
            <div className="results-pop">
              {filtered.map((inst) => (
                <button key={inst.id} onMouseDown={(e) => e.preventDefault()} onClick={() => select(inst)}>
                  <span>
                    {inst.name}
                    <div className="meta">
                      {inst.id} · {inst.state} · {inst.review_count} reviews
                    </div>
                  </span>
                  <Icon name="sparkles" size={15} />
                </button>
              ))}
            </div>
          )}
        </div>

        <div className="pill-list" style={{ marginTop: 16 }}>
          {institutions.slice(0, 10).map((inst) => (
            <button
              key={inst.id}
              className={`pill ${selected?.id === inst.id ? 'selected' : ''}`}
              onClick={() => select(inst)}
            >
              {inst.name}
            </button>
          ))}
        </div>
      </div>

      {loading && (
        <div className="card">
          <div className="skeleton" style={{ height: 26, width: '45%', marginBottom: 14 }} />
          <div className="skeleton" style={{ height: 160 }} />
        </div>
      )}

      {analysis && !loading && (
        <>
          <div className="grid cols-3">
            <div className="stat">
              <div className="icon">
                <Icon name="building" />
              </div>
              <div className="label">Institution</div>
              <div className="value" style={{ fontSize: 19 }}>
                {analysis.institution_name}
              </div>
              <div className="sub">
                {analysis.institution_id} · {analysis.state || '—'}
              </div>
            </div>
            <div className="stat">
              <div className="icon">
                <Icon name="chat" />
              </div>
              <div className="label">Reviews analysed</div>
              <div className="value">{analysis.total_reviews}</div>
              <div className="sub">{analysis.aspects.length} aspects covered</div>
            </div>
            <div className="stat">
              <div className="icon">
                <Icon name="target" />
              </div>
              <div className="label">Net sentiment score</div>
              <div className="value" style={{ color: overallScore >= 0 ? 'var(--pos)' : 'var(--neg)' }}>
                {overallScore > 0 ? `+${overallScore}` : overallScore}
              </div>
              <div className="sub">
                {analysis.overall?.positive_pct}% positive · dominant{' '}
                <span className={`badge ${analysis.overall?.dominant}`}>
                  {analysis.overall?.dominant}
                </span>
              </div>
            </div>
          </div>

          <div className="grid cols-3" style={{ marginTop: 18 }}>
            <div className="card">
              <h2>Sentiment split</h2>
              <OverallDonut overall={analysis.overall} height={230} />
            </div>
            <div className="card">
              <h2>
                Aspect profile <span className="hint">positive %</span>
              </h2>
              <AspectRadar rows={analysis.aspects} height={230} />
            </div>
            <div className="card">
              <h2>Strongest / weakest</h2>
              {[...analysis.aspects]
                .sort((a, b) => scoreOf(b) - scoreOf(a))
                .map((r, i, arr) => (
                  <div className="rank" key={r.aspect}>
                    <div className="no">{i + 1}</div>
                    <div className="grow">
                      <div className="name">{r.aspect}</div>
                      <div className="sub">{r.total} reviews</div>
                    </div>
                    <span className={`badge ${scoreOf(r) > 8 ? 'Positive' : scoreOf(r) < -8 ? 'Negative' : 'Neutral'}`}>
                      {scoreOf(r) > 0 ? `+${scoreOf(r)}` : scoreOf(r)}
                    </span>
                  </div>
                ))}
            </div>
          </div>

          <div className="card">
            <h2>
              Aspect volume <span className="hint">stacked by sentiment</span>
            </h2>
            <AspectStackedBar rows={analysis.aspects} series={SENTIMENTS} />
          </div>

          <div className="card">
            <h2>Aspect-wise sentiment distribution</h2>
            <AspectTable rows={analysis.aspects} />
          </div>
        </>
      )}

      {!analysis && !loading && (
        <div className="card">
          <div className="empty">
            <div className="big">🎓</div>
            Pick an institution above to see its aspect-wise sentiment dashboard.
          </div>
        </div>
      )}
    </>
  );
}
