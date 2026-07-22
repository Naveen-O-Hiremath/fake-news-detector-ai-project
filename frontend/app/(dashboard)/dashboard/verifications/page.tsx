"use client";

import { FileSearch } from "lucide-react";
import Link from "next/link";
import { useEffect, useState } from "react";
import { toast } from "sonner";

import { VerdictBadge } from "@/components/dashboard/verdict-badge";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Skeleton } from "@/components/ui/skeleton";
import { Table, TableBody, TableCell, TableHead, TableHeader, TableRow } from "@/components/ui/table";
import { apiClient } from "@/lib/api-client";
import { extractApiErrorMessage } from "@/lib/auth-actions";
import type { VerificationListResponse, VerificationRecordResponse } from "@/types/api";

export default function VerificationsPage() {
  const [records, setRecords] = useState<VerificationRecordResponse[] | null>(null);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    apiClient
      .get<VerificationListResponse>("/verifications", { params: { limit: 200 } })
      .then((res) => setRecords(res.data.items))
      .catch((err) => {
        const message = extractApiErrorMessage(err, "Could not load verifications");
        setError(message);
        toast.error(message);
      });
  }, []);

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-semibold tracking-tight">Verifications</h1>
        <p className="text-sm text-muted-foreground">
          Completed fact-checks, most recently verified first.
        </p>
      </div>

      <Card>
        <CardHeader>
          <CardTitle>All verifications</CardTitle>
        </CardHeader>
        <CardContent>
          {error && (
            <div className="flex flex-col items-center gap-2 py-10 text-center text-muted-foreground">
              <p className="text-sm font-medium text-foreground">{error}</p>
            </div>
          )}
          {!error && !records && (
            <div className="space-y-2">
              {Array.from({ length: 4 }).map((_, i) => (
                <Skeleton key={i} className="h-10 w-full" />
              ))}
            </div>
          )}
          {records && records.length === 0 && (
            <div className="flex flex-col items-center gap-2 py-10 text-center text-muted-foreground">
              <FileSearch className="size-8" />
              <p className="text-sm">No completed verifications yet.</p>
            </div>
          )}
          {records && records.length > 0 && (
            <Table>
              <TableHeader>
                <TableRow>
                  <TableHead>Summary</TableHead>
                  <TableHead>Verdict</TableHead>
                  <TableHead>Confidence</TableHead>
                  <TableHead>Verified</TableHead>
                </TableRow>
              </TableHeader>
              <TableBody>
                {records.map((record) => (
                  <TableRow key={record.article.id}>
                    <TableCell className="max-w-md">
                      <Link
                        href={`/dashboard/articles/${record.article.id}`}
                        className="line-clamp-1 font-medium hover:underline"
                      >
                        {record.report.explanation}
                      </Link>
                      <p className="text-xs text-muted-foreground capitalize">
                        {record.article.source_type} submission
                      </p>
                    </TableCell>
                    <TableCell>
                      <VerdictBadge verdict={record.report.verdict} />
                    </TableCell>
                    <TableCell className="text-muted-foreground">
                      {Math.round(record.report.confidence_score * 100)}%
                    </TableCell>
                    <TableCell className="text-muted-foreground">
                      {new Date(record.report.created_at).toLocaleString()}
                    </TableCell>
                  </TableRow>
                ))}
              </TableBody>
            </Table>
          )}
        </CardContent>
      </Card>
    </div>
  );
}
