"use client";

import { Bar, BarChart, CartesianGrid, Cell, ResponsiveContainer, Tooltip, XAxis, YAxis } from "recharts";

import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";

interface VerdictPoint {
  verdict: string;
  count: number;
  color: string;
}

// Placeholder data — replace with the analytics API (Phase 6). Colors map to
// the fixed status palette (good/warning/serious/critical), never reused
// for arbitrary series.
const PLACEHOLDER_DATA: VerdictPoint[] = [
  { verdict: "True", count: 312, color: "var(--status-good)" },
  { verdict: "Mostly true", count: 148, color: "var(--status-good)" },
  { verdict: "Mixed", count: 96, color: "var(--status-warning)" },
  { verdict: "Mostly false", count: 74, color: "var(--status-serious)" },
  { verdict: "False", count: 121, color: "var(--status-critical)" },
];

function VerdictTooltip({
  active,
  payload,
}: {
  active?: boolean;
  payload?: { payload: VerdictPoint }[];
}) {
  if (!active || !payload?.length) return null;
  const point = payload[0].payload;
  return (
    <div className="rounded-md border bg-card px-3 py-2 text-sm shadow-md">
      <div className="flex items-center gap-2">
        <span className="size-2 rounded-full" style={{ backgroundColor: point.color }} />
        <span className="font-medium">{point.verdict}</span>
        <span className="ml-auto tabular-nums text-muted-foreground">{point.count}</span>
      </div>
    </div>
  );
}

export function VerdictDistributionChart() {
  return (
    <Card className="col-span-3">
      <CardHeader>
        <CardTitle>Verdict distribution</CardTitle>
      </CardHeader>
      <CardContent className="h-80">
        <ResponsiveContainer width="100%" height="100%">
          <BarChart data={PLACEHOLDER_DATA} layout="vertical" margin={{ left: 8, right: 16 }}>
            <CartesianGrid horizontal={false} stroke="var(--chart-gridline)" />
            <XAxis type="number" tickLine={false} axisLine={false} stroke="var(--muted-foreground)" fontSize={12} />
            <YAxis
              type="category"
              dataKey="verdict"
              tickLine={false}
              axisLine={false}
              width={90}
              stroke="var(--muted-foreground)"
              fontSize={12}
            />
            <Tooltip content={<VerdictTooltip />} cursor={{ fill: "var(--accent)" }} />
            <Bar dataKey="count" radius={[0, 4, 4, 0]} maxBarSize={22}>
              {PLACEHOLDER_DATA.map((entry) => (
                <Cell key={entry.verdict} fill={entry.color} />
              ))}
            </Bar>
          </BarChart>
        </ResponsiveContainer>
      </CardContent>
    </Card>
  );
}
