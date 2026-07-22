import { Badge } from "@/components/ui/badge";
import type { Verdict } from "@/types/api";

const VERDICT_LABEL: Record<Verdict, string> = {
  true: "True",
  mostly_true: "Mostly true",
  mixed: "Mixed",
  mostly_false: "Mostly false",
  false: "False",
  unverifiable: "Unverifiable",
};

// Colors reuse the fixed status palette from verdict-distribution-chart.tsx —
// true/mostly_true=good, mixed=warning, mostly_false/false=serious/critical.
const VERDICT_CLASS: Record<Verdict, string> = {
  true: "border-transparent bg-[var(--status-good)]/15 text-[var(--status-good)]",
  mostly_true: "border-transparent bg-[var(--status-good)]/15 text-[var(--status-good)]",
  mixed: "border-transparent bg-[var(--status-warning)]/15 text-[var(--status-warning)]",
  mostly_false: "border-transparent bg-[var(--status-serious)]/15 text-[var(--status-serious)]",
  false: "border-transparent bg-[var(--status-critical)]/15 text-[var(--status-critical)]",
  unverifiable: "border-border text-muted-foreground",
};

export function VerdictBadge({ verdict, className }: { verdict: Verdict; className?: string }) {
  return (
    <Badge variant="outline" className={`${VERDICT_CLASS[verdict]} ${className ?? ""}`}>
      {VERDICT_LABEL[verdict]}
    </Badge>
  );
}
