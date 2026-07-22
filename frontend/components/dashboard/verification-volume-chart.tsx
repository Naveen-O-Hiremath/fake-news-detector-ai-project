"use client";

import {
  Area,
  AreaChart,
  CartesianGrid,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";

import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import type { DailyVolumeResponse } from "@/types/api";

function formatTickDate(isoDate: string): string {
  const d = new Date(`${isoDate}T00:00:00`);
  return d.toLocaleDateString(undefined, { month: "short", day: "numeric" });
}

function VolumeTooltip({
  active,
  payload,
  label,
}: {
  active?: boolean;
  payload?: { name: string; value: number; color: string }[];
  label?: string;
}) {
  if (!active || !payload?.length) return null;
  return (
    <div className="rounded-md border bg-card px-3 py-2 text-sm shadow-md">
      <p className="mb-1 font-medium">{label ? formatTickDate(label) : ""}</p>
      {payload.map((entry) => (
        <div key={entry.name} className="flex items-center gap-2 text-muted-foreground">
          <span className="size-2 rounded-full" style={{ backgroundColor: entry.color }} />
          <span className="capitalize">{entry.name}</span>
          <span className="ml-auto tabular-nums text-foreground">{entry.value}</span>
        </div>
      ))}
    </div>
  );
}

export function VerificationVolumeChart({ data }: { data: DailyVolumeResponse[] }) {
  const hasData = data.some((d) => d.verified > 0 || d.flagged > 0);

  return (
    <Card className="col-span-4">
      <CardHeader>
        <CardTitle>Verification volume</CardTitle>
      </CardHeader>
      <CardContent>
        <div className="h-72">
          {hasData ? (
            <ResponsiveContainer width="100%" height="100%">
              <AreaChart data={data} margin={{ left: -16, right: 8, top: 8 }}>
                <defs>
                  <linearGradient id="verifiedFill" x1="0" y1="0" x2="0" y2="1">
                    <stop offset="0%" stopColor="var(--chart-1)" stopOpacity={0.25} />
                    <stop offset="100%" stopColor="var(--chart-1)" stopOpacity={0} />
                  </linearGradient>
                  <linearGradient id="flaggedFill" x1="0" y1="0" x2="0" y2="1">
                    <stop offset="0%" stopColor="var(--chart-4)" stopOpacity={0.25} />
                    <stop offset="100%" stopColor="var(--chart-4)" stopOpacity={0} />
                  </linearGradient>
                </defs>
                <CartesianGrid vertical={false} stroke="var(--chart-gridline)" />
                <XAxis
                  dataKey="date"
                  tickFormatter={formatTickDate}
                  tickLine={false}
                  axisLine={false}
                  stroke="var(--muted-foreground)"
                  fontSize={12}
                  minTickGap={24}
                />
                <YAxis
                  allowDecimals={false}
                  tickLine={false}
                  axisLine={false}
                  stroke="var(--muted-foreground)"
                  fontSize={12}
                />
                <Tooltip content={<VolumeTooltip />} />
                <Area
                  type="monotone"
                  dataKey="verified"
                  name="verified"
                  stroke="var(--chart-1)"
                  strokeWidth={2}
                  fill="url(#verifiedFill)"
                />
                <Area
                  type="monotone"
                  dataKey="flagged"
                  name="flagged"
                  stroke="var(--chart-4)"
                  strokeWidth={2}
                  fill="url(#flaggedFill)"
                />
              </AreaChart>
            </ResponsiveContainer>
          ) : (
            <div className="flex h-full items-center justify-center text-sm text-muted-foreground">
              No verification activity in the last 14 days.
            </div>
          )}
        </div>
        <div className="mt-3 flex items-center gap-4 text-xs text-muted-foreground">
          <span className="flex items-center gap-1.5">
            <span className="size-2 rounded-full" style={{ backgroundColor: "var(--chart-1)" }} />
            Verified
          </span>
          <span className="flex items-center gap-1.5">
            <span className="size-2 rounded-full" style={{ backgroundColor: "var(--chart-4)" }} />
            Flagged for review
          </span>
        </div>
      </CardContent>
    </Card>
  );
}
