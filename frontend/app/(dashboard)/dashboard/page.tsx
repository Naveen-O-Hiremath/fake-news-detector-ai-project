import { CheckCircle2, FileText, ShieldAlert, Timer } from "lucide-react";

import { StatCard } from "@/components/dashboard/stat-card";
import { VerdictDistributionChart } from "@/components/dashboard/verdict-distribution-chart";
import { VerificationVolumeChart } from "@/components/dashboard/verification-volume-chart";

// Placeholder figures — wired to the real analytics API in Phase 6.
const STATS = [
  { label: "Articles processed", value: "12,483", icon: FileText, trend: { value: "8.1%", direction: "up" as const } },
  { label: "Verified true", value: "9,102", icon: CheckCircle2, trend: { value: "3.4%", direction: "up" as const } },
  { label: "Flagged false", value: "1,246", icon: ShieldAlert, trend: { value: "2.0%", direction: "down" as const } },
  { label: "Pending review", value: "184", icon: Timer },
];

export default function DashboardOverviewPage() {
  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-semibold tracking-tight">Overview</h1>
        <p className="text-sm text-muted-foreground">
          Fact-checking activity across your organization.
        </p>
      </div>

      <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
        {STATS.map((stat) => (
          <StatCard key={stat.label} {...stat} />
        ))}
      </div>

      <div className="grid grid-cols-1 gap-4 lg:grid-cols-7">
        <VerificationVolumeChart />
        <VerdictDistributionChart />
      </div>
    </div>
  );
}
