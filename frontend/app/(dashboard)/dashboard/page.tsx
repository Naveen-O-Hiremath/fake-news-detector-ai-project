"use client";

import { CheckCircle2, FileText, ShieldAlert, Timer } from "lucide-react";
import { useEffect, useState } from "react";
import { toast } from "sonner";

import { RecentActivity } from "@/components/dashboard/recent-activity";
import { StatCard } from "@/components/dashboard/stat-card";
import { Skeleton } from "@/components/ui/skeleton";
import { VerdictDistributionChart } from "@/components/dashboard/verdict-distribution-chart";
import { VerificationVolumeChart } from "@/components/dashboard/verification-volume-chart";
import { apiClient } from "@/lib/api-client";
import { extractApiErrorMessage } from "@/lib/auth-actions";
import type { DashboardStatsResponse, VerificationListResponse, VerificationRecordResponse } from "@/types/api";

export default function DashboardOverviewPage() {
  const [stats, setStats] = useState<DashboardStatsResponse | null>(null);
  const [recent, setRecent] = useState<VerificationRecordResponse[] | null>(null);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    Promise.all([
      apiClient.get<DashboardStatsResponse>("/articles/stats"),
      apiClient.get<VerificationListResponse>("/verifications", { params: { limit: 8 } }),
    ])
      .then(([statsRes, verificationsRes]) => {
        setStats(statsRes.data);
        setRecent(verificationsRes.data.items);
      })
      .catch((err) => {
        const message = extractApiErrorMessage(err, "Could not load dashboard data");
        setError(message);
        toast.error(message);
      });
  }, []);

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-semibold tracking-tight">Overview</h1>
        <p className="text-sm text-muted-foreground">Your fact-checking activity.</p>
      </div>

      {error && (
        <div className="rounded-lg border border-destructive/30 bg-destructive/5 px-4 py-3 text-sm text-destructive">
          {error}
        </div>
      )}

      {!error && !stats && (
        <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
          {Array.from({ length: 4 }).map((_, i) => (
            <Skeleton key={i} className="h-24 w-full" />
          ))}
        </div>
      )}

      {stats && (
        <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
          <StatCard label="Articles processed" value={stats.total_articles.toLocaleString()} icon={FileText} />
          <StatCard
            label="Verified true"
            value={stats.verified_count.toLocaleString()}
            icon={CheckCircle2}
          />
          <StatCard
            label="Flagged false"
            value={stats.flagged_count.toLocaleString()}
            icon={ShieldAlert}
          />
          <StatCard label="Pending review" value={stats.pending_count.toLocaleString()} icon={Timer} />
        </div>
      )}

      {stats && (
        <div className="grid grid-cols-1 gap-4 lg:grid-cols-7">
          <VerificationVolumeChart data={stats.daily_volume} />
          <VerdictDistributionChart data={stats.verdict_distribution} />
        </div>
      )}

      {recent && (
        <div className="grid grid-cols-1 gap-4 lg:grid-cols-7">
          <RecentActivity records={recent} />
        </div>
      )}
    </div>
  );
}
