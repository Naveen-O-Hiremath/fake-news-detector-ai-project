import type { LucideIcon } from "lucide-react";

import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { cn } from "@/lib/utils";

interface StatCardProps {
  label: string;
  value: string;
  icon: LucideIcon;
  trend?: { value: string; direction: "up" | "down" };
}

export function StatCard({ label, value, icon: Icon, trend }: StatCardProps) {
  return (
    <Card>
      <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
        <CardTitle className="text-sm font-medium text-muted-foreground">{label}</CardTitle>
        <Icon className="size-4 text-muted-foreground" />
      </CardHeader>
      <CardContent>
        <div className="text-2xl font-semibold tabular-nums">{value}</div>
        {trend && (
          <p
            className={cn(
              "mt-1 text-xs",
              trend.direction === "up" ? "text-[var(--status-good)]" : "text-[var(--status-critical)]",
            )}
          >
            {trend.direction === "up" ? "↑" : "↓"} {trend.value} vs last period
          </p>
        )}
      </CardContent>
    </Card>
  );
}
