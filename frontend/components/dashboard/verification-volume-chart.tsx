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

interface VolumePoint {
  date: string;
  verified: number;
  flagged: number;
}

// Placeholder data — replace with the analytics API (Phase 6: dashboard &
// analytics). Shape mirrors the eventual `/analytics/verification-volume` response.
const PLACEHOLDER_DATA: VolumePoint[] = [
  { date: "Jul 7", verified: 42, flagged: 9 },
  { date: "Jul 8", verified: 51, flagged: 12 },
  { date: "Jul 9", verified: 47, flagged: 8 },
  { date: "Jul 10", verified: 58, flagged: 14 },
  { date: "Jul 11", verified: 63, flagged: 11 },
  { date: "Jul 12", verified: 55, flagged: 16 },
  { date: "Jul 13", verified: 71, flagged: 13 },
  { date: "Jul 14", verified: 68, flagged: 10 },
  { date: "Jul 15", verified: 74, flagged: 15 },
  { date: "Jul 16", verified: 80, flagged: 18 },
  { date: "Jul 17", verified: 77, flagged: 12 },
  { date: "Jul 18", verified: 85, flagged: 17 },
  { date: "Jul 19", verified: 91, flagged: 14 },
  { date: "Jul 20", verified: 88, flagged: 19 },
];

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
      <p className="mb-1 font-medium">{label}</p>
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

export function VerificationVolumeChart() {
  return (
    <Card className="col-span-4">
      <CardHeader>
        <CardTitle>Verification volume</CardTitle>
      </CardHeader>
      <CardContent>
        <div className="h-72">
          <ResponsiveContainer width="100%" height="100%">
            <AreaChart data={PLACEHOLDER_DATA} margin={{ left: -16, right: 8, top: 8 }}>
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
                tickLine={false}
                axisLine={false}
                stroke="var(--muted-foreground)"
                fontSize={12}
                minTickGap={24}
              />
              <YAxis tickLine={false} axisLine={false} stroke="var(--muted-foreground)" fontSize={12} />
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
