"use client";

import { Bar, BarChart, CartesianGrid, Cell, ResponsiveContainer, Tooltip, XAxis, YAxis } from "recharts";

import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import type { VerdictCountResponse } from "@/types/api";

interface VerdictPoint {
  verdict: string;
  count: number;
  color: string;
}

// Colors map to the fixed status palette (good/warning/serious/critical),
// never reused for arbitrary series.
const VERDICT_META: Record<VerdictCountResponse["verdict"], { label: string; color: string }> = {
  true: { label: "True", color: "var(--status-good)" },
  mostly_true: { label: "Mostly true", color: "var(--status-good)" },
  mixed: { label: "Mixed", color: "var(--status-warning)" },
  mostly_false: { label: "Mostly false", color: "var(--status-serious)" },
  false: { label: "False", color: "var(--status-critical)" },
  unverifiable: { label: "Unverifiable", color: "var(--muted-foreground)" },
};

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

export function VerdictDistributionChart({ data }: { data: VerdictCountResponse[] }) {
  const points: VerdictPoint[] = data.map((d) => ({
    verdict: VERDICT_META[d.verdict].label,
    count: d.count,
    color: VERDICT_META[d.verdict].color,
  }));
  const hasData = points.some((p) => p.count > 0);

  return (
    <Card className="col-span-3">
      <CardHeader>
        <CardTitle>Verdict distribution</CardTitle>
      </CardHeader>
      <CardContent className="h-80">
        {hasData ? (
          <ResponsiveContainer width="100%" height="100%">
            <BarChart data={points} layout="vertical" margin={{ left: 8, right: 16 }}>
              <CartesianGrid horizontal={false} stroke="var(--chart-gridline)" />
              <XAxis
                type="number"
                allowDecimals={false}
                tickLine={false}
                axisLine={false}
                stroke="var(--muted-foreground)"
                fontSize={12}
              />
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
                {points.map((entry) => (
                  <Cell key={entry.verdict} fill={entry.color} />
                ))}
              </Bar>
            </BarChart>
          </ResponsiveContainer>
        ) : (
          <div className="flex h-full items-center justify-center text-sm text-muted-foreground">
            No verified articles yet.
          </div>
        )}
      </CardContent>
    </Card>
  );
}
