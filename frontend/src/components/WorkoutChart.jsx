import {
  CartesianGrid,
  Line,
  LineChart,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";

export default function WorkoutChart({ sessions }) {
  const data = [...sessions]
    .reverse()
    .slice(-8)
    .map((session, index) => ({
      label: `#${index + 1}`,
      reps: session.repetitions,
      exercise: session.exercise_name,
    }));

  if (!data.length) {
    return (
      <div className="chart-empty">
        <span className="chart-empty-mark" aria-hidden="true"><i /><i /><i /><i /></span>
        <strong>Your first session will start the chart</strong>
        <span>Completed workout repetitions appear here.</span>
      </div>
    );
  }

  return (
    <div className="chart-wrap" role="img" aria-label="Completed repetitions per workout session">
      <ResponsiveContainer width="100%" height="100%">
        <LineChart data={data} margin={{ top: 10, right: 12, left: -18, bottom: 0 }}>
          <CartesianGrid stroke="#2a332d" strokeDasharray="3 6" vertical={false} />
          <XAxis dataKey="label" tick={{ fill: "#89938b", fontSize: 12 }} axisLine={false} tickLine={false} />
          <YAxis allowDecimals={false} tick={{ fill: "#89938b", fontSize: 12 }} axisLine={false} tickLine={false} />
          <Tooltip
            contentStyle={{ background: "#202822", border: "1px solid #354139", borderRadius: 8, color: "#f3f5f1" }}
            formatter={(value, _name, item) => [`${value} reps`, item.payload.exercise]}
            labelFormatter={(label) => `Workout ${label.slice(1)}`}
          />
          <Line dataKey="reps" type="monotone" stroke="#b5f45b" strokeWidth={3} dot={{ r: 4, fill: "#b5f45b", stroke: "#19201a", strokeWidth: 2 }} activeDot={{ r: 6 }} />
        </LineChart>
      </ResponsiveContainer>
    </div>
  );
}