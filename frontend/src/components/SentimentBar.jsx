const COLORS = { Positive: '#2f9e44', Negative: '#e03131', Neutral: '#f0a500' };

export const sentimentColor = (s) => COLORS[s] || '#9aa2b5';

export default function SentimentBar({ row, height = 12 }) {
  const total = row.total || 0;
  const share = (n) => (total ? (n / total) * 100 : 0);
  return (
    <div className="bar-track" style={{ height }} title={`${row.aspect}: ${row.total} reviews`}>
      <div className="p" style={{ width: `${share(row.positive)}%` }} />
      <div className="n" style={{ width: `${share(row.negative)}%` }} />
      <div className="u" style={{ width: `${share(row.neutral)}%` }} />
    </div>
  );
}

export function Legend() {
  return (
    <div className="legend">
      <span>
        <i style={{ background: COLORS.Positive }} /> Positive
      </span>
      <span>
        <i style={{ background: COLORS.Negative }} /> Negative
      </span>
      <span>
        <i style={{ background: COLORS.Neutral }} /> Neutral
      </span>
    </div>
  );
}
