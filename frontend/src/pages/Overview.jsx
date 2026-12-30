import { useEffect, useState } from 'react';
import api, { errorMessage } from '../api/client';
import AspectTable, { scoreOf } from '../components/AspectTable';
import { AspectStackedBar, OverallDonut, TopInstitutionsBar } from '../components/Charts';
import Icon from '../components/Icons';

const SENTIMENTS = ['Positive', 'Negative', 'Neutral'];

function Kpi({ icon, label, value, sub }) {
  return (
    <div className="stat">
      <div className="icon">
        <Icon name={icon} />
      </div>
      <div className="label">{label}</div>
      <div className="value">{value}</div>
      <div className="sub">{sub}</div>
    </div>
  );
}

function Skeleton() {
  return (
    <div className="grid cols-4">
      {[0, 1, 2, 3].map((i) => (
        <div className="stat" key={i}>
          <div className="skeleton" style={{ width: 60, height: 34, marginBottom: 12 }} />
          <div className="skeleton" style={{ width: '70%', height: 22 }} />
        </div>
      ))}
    </div>
  );
}

export default function Overview() {
  const [stats, setStats] = useState(null);
  const [aspects, setAspects] = useState([]);
  const [top, setTop] = useState([]);
  const [error, setError] = useState('');
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    let cancelled = false;
    (async () => {
      try {
        const [s, a, inst] = await Promise.all([
          api.get('/analysis/stats'),
          api.get('/analysis/aspects'),
          api.get('/analysis/institutions', { params: { limit: 6 } }),
        ]);
        if (cancelled) return;
        setStats(s.data);
        setAspects(a.data);

        // spread the sample across the list so the ranking isn't all same-family names
        const stride = Math.max(1, Math.floor(inst.data.length / 6));
        const sample = inst.data.filter((_, i) => i % stride === 0).slice(0, 6);
        const details = await Promise.all(
          sample.map((i) => api.get(`/analysis/${i.id}`).then((r) => r.data).catch(() => null))
        );
        if (cancelled) return;
        const ranked = details
          .filter(Boolean)
          .map((d) => ({
            id: d.institution_id,
            name: d.institution_name,
            reviews: d.total_reviews,
            positivePct: d.overall?.positive_pct ?? 0,
          }))
          .sort((x, y) => y.positivePct - x.positivePct);
        setTop(ranked);
      } catch (err) {
        if (!cancelled) setError(errorMessage(err));
      } finally {
        if (!cancelled) setLoading(false);
      }
    })();
    return () => {
      cancelled = true;
    };
  }, []);

  const leaderboard = [...aspects].sort((a, b) => scoreOf(b) - scoreOf(a));
  const overall = stats && {
    positive: stats.sentiment.Positive,
    negative: stats.sentiment.Negative,
    neutral: stats.sentiment.Neutral,
  };

  return (
    <>
      <div className="topbar">
        <div>
          <h1>EduConnect overview</h1>
          <p>Campus sentiment intelligence across institutions, aspects and reviews.</p>
        </div>
        <span className="chip">
          <Icon name="database" size={15} />
          {stats ? `model · ${stats.model}` : 'loading…'}
        </span>
      </div>

      {error && <div className="alert error">{error}</div>}
      {loading && <Skeleton />}

      {!loading && stats && (
        <>
          <div className="grid cols-4">
            <Kpi
              icon="chat"
              label="Reviews analysed"
              value={stats.total_reviews.toLocaleString()}
              sub="synthetic + user submitted"
            />
            <Kpi
              icon="building"
              label="Institutions"
              value={stats.institutions}
              sub={`${stats.states ?? '—'} states covered`}
            />
            <Kpi
              icon="layers"
              label="Aspects tracked"
              value={stats.aspects}
              sub="faculty → fees"
            />
            <Kpi
              icon="star"
              label="Positive share"
              value={`${stats.sentiment.positive_pct}%`}
              sub={`${stats.sentiment.negative_pct}% negative · ${stats.sentiment.neutral_pct}% neutral`}
            />
          </div>

          <div className="grid cols-2" style={{ marginTop: 18 }}>
            <div className="card">
              <h2>
                Overall sentiment <span className="hint">all institutions</span>
              </h2>
              <OverallDonut overall={overall} />
            </div>

            <div className="card">
              <h2>
                Aspect leaderboard <span className="hint">net sentiment score</span>
              </h2>
              {leaderboard.map((r, i) => (
                <div className="rank" key={r.aspect}>
                  <div className="no">{i + 1}</div>
                  <div className="grow">
                    <div className="name">{r.aspect}</div>
                    <div className="sub">
                      {r.total} reviews · {r.positive_pct}% positive
                    </div>
                  </div>
                  <span className={`badge ${r.dominant}`}>{r.dominant}</span>
                </div>
              ))}
            </div>
          </div>

          <div className="grid cols-2">
            <div className="card">
              <h2>
                Aspect volume <span className="hint">positive / negative / neutral</span>
              </h2>
              <AspectStackedBar rows={aspects} series={SENTIMENTS} />
            </div>

            <div className="card">
              <h2>
                Top institutions <span className="hint">by positive share</span>
              </h2>
              {top.length ? (
                <TopInstitutionsBar items={top} />
              ) : (
                <div className="empty">Ranking institutions…</div>
              )}
            </div>
          </div>

          <div className="card">
            <h2>
              Aspect-wise breakdown <span className="hint">dataset-wide</span>
            </h2>
            <AspectTable rows={aspects} />
          </div>
        </>
      )}
    </>
  );
}
