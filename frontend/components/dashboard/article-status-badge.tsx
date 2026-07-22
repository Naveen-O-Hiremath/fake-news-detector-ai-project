import { Loader2 } from "lucide-react";

import { Badge } from "@/components/ui/badge";
import type { ArticleStatus } from "@/types/api";

const STATUS_LABEL: Record<ArticleStatus, string> = {
  pending: "Pending",
  processing: "Processing",
  verified: "Verified",
  failed: "Failed",
};

const STATUS_CLASS: Record<ArticleStatus, string> = {
  pending: "border-border text-muted-foreground",
  processing: "border-transparent bg-[var(--status-warning)]/15 text-[var(--status-warning)]",
  verified: "border-transparent bg-[var(--status-good)]/15 text-[var(--status-good)]",
  failed: "border-transparent bg-[var(--status-critical)]/15 text-[var(--status-critical)]",
};

export function ArticleStatusBadge({ status }: { status: ArticleStatus }) {
  return (
    <Badge variant="outline" className={STATUS_CLASS[status]}>
      {status === "processing" && <Loader2 className="size-3 animate-spin" />}
      {STATUS_LABEL[status]}
    </Badge>
  );
}
