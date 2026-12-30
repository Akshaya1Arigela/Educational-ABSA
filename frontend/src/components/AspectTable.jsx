import SentimentBar, { Legend } from './SentimentBar';

/** Sentiment score: positive share minus negative share (-100..100). */
export const scoreOf = (r) => Math.round((r.positive_pct || 0) - (r.negative_pct || 0));

function ScorePill({ score }) {
  const cls = score > 8 ? 'Positive' : score < -8 ? 'Negative' : 'Neutral';
  return <span className={`badge ${cls}`}>{score > 0 ? `+${score}` : score}</span>;
}

export default function AspectTable({ rows, showOverall = false, showScore = true }) {
  if (!rows?.length)
    return (
      <div className="empty">
        <div className="big">📊</div>
        No aspect data available yet.
      </div>
    );

  const list = showOverall ? rows : rows.filter((r) => r.aspect !== 'Overall');

  return (
    <div className="table-scroll">
      <table>
        <thead>
          <tr>
            <th>Aspect</th>
            <th className="num">Reviews</th>
            <th className="num">+ ve</th>
            <th className="num">− ve</th>
            <th className="num">Neutral</th>
            <th>Distribution</th>
            {showScore && <th className="num">Score</th>}
            <th>Dominant</th>
          </tr>
        </thead>
        <tbody>
          {list.map((r) => (
            <tr key={r.aspect}>
              <td>
                <strong>{r.aspect}</strong>
                <div className="muted">{r.positive_pct}% positive</div>
              </td>
              <td className="num">{r.total}</td>
              <td className="num" style={{ color: 'var(--pos)' }}>{r.positive}</td>
              <td className="num" style={{ color: 'var(--neg)' }}>{r.negative}</td>
              <td className="num">{r.neutral}</td>
              <td style={{ width: '28%' }}>
                <SentimentBar row={r} />
              </td>
              {showScore && (
                <td className="num">
                  <ScorePill score={scoreOf(r)} />
                </td>
              )}
              <td>
                <span className={`badge ${r.dominant}`}>{r.dominant}</span>
              </td>
            </tr>
          ))}
        </tbody>
      </table>
      <Legend />
    </div>
  );
}
