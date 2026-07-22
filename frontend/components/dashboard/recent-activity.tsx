"use client";

import { formatDistanceToNow } from "date-fns";
import { Newspaper } from "lucide-react";
import Link from "next/link";

import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { VerdictBadge } from "@/components/dashboard/verdict-badge";
import type { VerificationRecordResponse } from "@/types/api";

export function RecentActivity({ records }: { records: VerificationRecordResponse[] }) {
  return (
    <Card className="col-span-7">
      <CardHeader>
        <CardTitle>Recent analysis activity</CardTitle>
      </CardHeader>
      <CardContent>
        {records.length === 0 ? (
          <div className="flex flex-col items-center gap-2 py-10 text-center text-muted-foreground">
            <Newspaper className="size-8" />
            <p className="text-sm">No analyses yet — submit an article to see activity here.</p>
          </div>
        ) : (
          <ol className="relative space-y-5 border-l border-border pl-5">
            {records.map((record) => (
              <li key={record.article.id} className="relative">
                <span className="absolute top-1.5 -left-[25px] size-2.5 rounded-full bg-border" />
                <Link
                  href={`/dashboard/articles/${record.article.id}`}
                  className="group flex flex-col gap-1 sm:flex-row sm:items-center sm:justify-between"
                >
                  <div className="min-w-0">
                    <p className="truncate text-sm font-medium group-hover:underline">
                      {record.report.explanation}
                    </p>
                    <p className="text-xs text-muted-foreground capitalize">
                      {record.article.source_type} submission
                      {record.article.source_url ? ` · ${record.article.source_url}` : ""}
                    </p>
                  </div>
                  <div className="flex shrink-0 items-center gap-3">
                    <VerdictBadge verdict={record.report.verdict} />
                    <span className="text-xs whitespace-nowrap text-muted-foreground">
                      {formatDistanceToNow(new Date(record.report.created_at), { addSuffix: true })}
                    </span>
                  </div>
                </Link>
              </li>
            ))}
          </ol>
        )}
      </CardContent>
    </Card>
  );
}
