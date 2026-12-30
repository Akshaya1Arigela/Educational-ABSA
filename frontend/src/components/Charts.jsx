import {
  Bar,
  BarChart,
  CartesianGrid,
  Cell,
  Legend as RLegend,
  PolarAngleAxis,
  PolarGrid,
  PolarRadiusAxis,
  Pie,
  PieChart,
  Radar,
  RadarChart,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from 'recharts';
import { sentimentColor } from './SentimentBar';

const ASPECT_SHORT = (a) => (a.length > 12 ? `${a.slice(0, 11)}…` : a);

export function OverallDonut({ overall, height = 250 }) {
  if (!overall) return null;
  const data = [
    { name: 'Positive', value: overall.positive },
    { name: 'Negative', value: overall.negative },
    { name: 'Neutral', value: overall.neutral },
  ];
  return (
    <ResponsiveContainer width="100%" height={height}>
      <PieChart>
        <Pie
          data={data}
          dataKey="value"
          nameKey="name"
          innerRadius={62}
          outerRadius={95}
          paddingAngle={3}
          stroke="none"
        >
          {data.map((e) => (
            <Cell key={e.name} fill={sentimentColor(e.name)} />
          ))}
        </Pie>
        <Tooltip
          contentStyle={{ borderRadius: 12, border: '1px solid #e6e9f4', fontSize: 13 }}
        />
        <RLegend />
      </PieChart>
    </ResponsiveContainer>
  );
}

export function AspectStackedBar({ rows, series }) {
  const data = rows.map((r) => ({
    aspect: ASPECT_SHORT(r.aspect),
    Positive: r.positive,
    Negative: r.negative,
    Neutral: r.neutral,
  }));
  return (
    <ResponsiveContainer width="100%" height={330}>
      <BarChart data={data} margin={{ top: 8, right: 8, left: -18, bottom: 72 }}>
        <CartesianGrid strokeDasharray="3 3" vertical={false} stroke="#eef0f8" />
        <XAxis dataKey="aspect" angle={-32} textAnchor="end" interval={0} tick={{ fontSize: 11 }} />
        <YAxis allowDecimals={false} tick={{ fontSize: 12 }} />
        <Tooltip
          cursor={{ fill: 'rgba(79,91,213,0.06)' }}
          contentStyle={{ borderRadius: 12, border: '1px solid #e6e9f4', fontSize: 13 }}
        />
        <RLegend />
        {series.map((name) => (
          <Bar key={name} dataKey={name} stackId="a" fill={sentimentColor(name)} radius={[4, 4, 0, 0]} />
        ))}
      </BarChart>
    </ResponsiveContainer>
  );
}

/** Radar profile of one institution: positive % per aspect. */
export function AspectRadar({ rows, height = 300 }) {
  const data = rows.map((r) => ({ aspect: ASPECT_SHORT(r.aspect), score: r.positive_pct }));
  return (
    <ResponsiveContainer width="100%" height={height}>
      <RadarChart data={data} outerRadius="72%">
        <PolarGrid stroke="#e6e9f4" />
        <PolarAngleAxis dataKey="aspect" tick={{ fontSize: 10.5, fill: '#6a7290' }} />
        <PolarRadiusAxis angle={90} domain={[0, 100]} tick={{ fontSize: 10 }} />
        <Radar
          name="Positive %"
          dataKey="score"
          stroke="#4f5bd5"
          fill="#4f5bd5"
          fillOpacity={0.35}
        />
        <Tooltip contentStyle={{ borderRadius: 12, border: '1px solid #e6e9f4', fontSize: 13 }} />
      </RadarChart>
    </ResponsiveContainer>
  );
}

/** Overlaid radar profiles for 2-3 institutions. */
export function ComparisonRadar({ labels, rowsByLabel, height = 340 }) {
  if (!labels?.length) return null;
  const palette = ['#4f5bd5', '#8b5cf6', '#16a34a'];
  const aspects = Object.keys(rowsByLabel[labels[0]] || {}).length
    ? Object.keys(rowsByLabel[labels[0]])
    : [];
  const data = aspects.map((aspect) => {
    const point = { aspect: ASPECT_SHORT(aspect) };
    labels.forEach((label) => {
      point[label] = rowsByLabel[label]?.[aspect]?.positive_pct ?? 0;
    });
    return point;
  });

  return (
    <ResponsiveContainer width="100%" height={height}>
      <RadarChart data={data} outerRadius="70%">
        <PolarGrid stroke="#e6e9f4" />
        <PolarAngleAxis dataKey="aspect" tick={{ fontSize: 10.5, fill: '#6a7290' }} />
        <PolarRadiusAxis angle={90} domain={[0, 100]} tick={{ fontSize: 10 }} />
        {labels.map((label, i) => (
          <Radar
            key={label}
            name={label}
            dataKey={label}
            stroke={palette[i % palette.length]}
            fill={palette[i % palette.length]}
            fillOpacity={0.16}
          />
        ))}
        <RLegend />
        <Tooltip contentStyle={{ borderRadius: 12, border: '1px solid #e6e9f4', fontSize: 13 }} />
      </RadarChart>
    </ResponsiveContainer>
  );
}

/** Horizontal bar chart for top institutions by positive share. */
export function TopInstitutionsBar({ items, height = 300 }) {
  const data = items.map((i) => ({
    name: i.name.length > 26 ? `${i.name.slice(0, 24)}…` : i.name,
    'Positive %': i.positivePct,
  }));
  return (
    <ResponsiveContainer width="100%" height={height}>
      <BarChart data={data} layout="vertical" margin={{ top: 4, right: 16, left: 8, bottom: 4 }}>
        <CartesianGrid horizontal={false} stroke="#eef0f8" />
        <XAxis type="number" domain={[0, 100]} tick={{ fontSize: 11.5 }} />
        <YAxis type="category" dataKey="name" width={170} tick={{ fontSize: 11.5 }} />
        <Tooltip
          cursor={{ fill: 'rgba(79,91,213,0.06)' }}
          contentStyle={{ borderRadius: 12, border: '1px solid #e6e9f4', fontSize: 13 }}
        />
        <Bar dataKey="Positive %" fill="#4f5bd5" radius={[0, 7, 7, 0]} barSize={16} />
      </BarChart>
    </ResponsiveContainer>
  );
}
