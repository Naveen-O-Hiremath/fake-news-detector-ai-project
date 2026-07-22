"use client";

import { AlertTriangle, ArrowLeft, CheckCircle2, HelpCircle, XCircle } from "lucide-react";
import Link from "next/link";
import { useParams } from "next/navigation";
import { useEffect, useRef, useState } from "react";
import { toast } from "sonner";

import { ArticleStatusBadge } from "@/components/dashboard/article-status-badge";
import { VerdictBadge } from "@/components/dashboard/verdict-badge";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Separator } from "@/components/ui/separator";
import { Skeleton } from "@/components/ui/skeleton";
import { apiClient } from "@/lib/api-client";
import { extractApiErrorMessage } from "@/lib/auth-actions";
import type { ArticleWithReportResponse, ExtractedClaimResponse } from "@/types/api";

const POLL_INTERVAL_MS = 3000;

const ASSESSMENT_ICON: Record<ExtractedClaimResponse["assessment"], typeof CheckCircle2> = {
  supported: CheckCircle2,
  unsupported: XCircle,
  misleading: AlertTriangle,
  unverifiable: HelpCircle,
};

const ASSESSMENT_COLOR: Record<ExtractedClaimResponse["assessment"], string> = {
  supported: "text-[var(--status-good)]",
  unsupported: "text-[var(--status-critical)]",
  misleading: "text-[var(--status-warning)]",
  unverifiable: "text-muted-foreground",
};

export default function ArticleDetailPage() {
  const params = useParams<{ id: string }>();
  const articleId = params.id;

  const [result, setResult] = useState<ArticleWithReportResponse | null>(null);
  const [error, setError] = useState<string | null>(null);
  const intervalRef = useRef<ReturnType<typeof setInterval> | null>(null);

  useEffect(() => {
    let cancelled = false;

    function load() {
      apiClient
        .get<ArticleWithReportResponse>(`/articles/${articleId}`)
        .then((res) => {
          if (cancelled) return;
          setResult(res.data);
          if (res.data.article.status === "verified" || res.data.article.status === "failed") {
            if (intervalRef.current) {
              clearInterval(intervalRef.current);
              intervalRef.current = null;
            }
          }
        })
        .catch((err) => {
          if (cancelled) return;
          const message = extractApiErrorMessage(err, "Could not load this article");
          setError(message);
          toast.error(message);
          if (intervalRef.current) {
            clearInterval(intervalRef.current);
            intervalRef.current = null;
          }
        });
    }

    load();
    intervalRef.current = setInterval(load, POLL_INTERVAL_MS);

    return () => {
      cancelled = true;
      if (intervalRef.current) clearInterval(intervalRef.current);
    };
  }, [articleId]);

  return (
    <div className="space-y-6">
      <Button variant="ghost" size="sm" nativeButton={false} render={<Link href="/dashboard/articles" />}>
        <ArrowLeft className="size-4" data-icon="inline-start" />
        Back to articles
      </Button>

      {error && (
        <Card>
          <CardContent className="flex flex-col items-center gap-2 py-10 text-center">
            <p className="text-sm font-medium">{error}</p>
          </CardContent>
        </Card>
      )}

      {!error && !result && (
        <Card>
          <CardContent className="space-y-3 py-6">
            <Skeleton className="h-6 w-1/3" />
            <Skeleton className="h-4 w-full" />
            <Skeleton className="h-4 w-full" />
            <Skeleton className="h-4 w-2/3" />
          </CardContent>
        </Card>
      )}

      {result && (
        <>
          <Card>
            <CardHeader className="flex-row items-center justify-between">
              <div>
                <CardTitle className="capitalize">{result.article.source_type} submission</CardTitle>
                {result.article.source_url && (
                  <a
                    href={result.article.source_url}
                    target="_blank"
                    rel="noreferrer"
                    className="text-sm text-primary underline-offset-4 hover:underline"
                  >
                    {result.article.source_url}
                  </a>
                )}
              </div>
              <ArticleStatusBadge status={result.article.status} />
            </CardHeader>
            <CardContent className="text-sm text-muted-foreground">
              Submitted {new Date(result.article.created_at).toLocaleString()}
              {result.article.language && ` · Detected language: ${result.article.language}`}
            </CardContent>
          </Card>

          {result.article.status === "pending" || result.article.status === "processing" ? (
            <Card>
              <CardContent className="flex flex-col items-center gap-3 py-12 text-center">
                <Skeleton className="size-10 rounded-full" />
                <p className="text-sm font-medium">Analyzing content…</p>
                <p className="text-sm text-muted-foreground">
                  Extracting claims and searching for evidence. This page updates automatically.
                </p>
              </CardContent>
            </Card>
          ) : null}

          {result.article.status === "failed" && (
            <Card>
              <CardContent className="flex flex-col items-center gap-2 py-10 text-center">
                <XCircle className="size-8 text-[var(--status-critical)]" />
                <p className="text-sm font-medium">Analysis failed</p>
                {result.article.error_message && (
                  <p className="text-sm text-muted-foreground">{result.article.error_message}</p>
                )}
              </CardContent>
            </Card>
          )}

          {result.report && (
            <>
              <Card>
                <CardHeader className="flex-row items-center justify-between">
                  <CardTitle>Verdict</CardTitle>
                  <VerdictBadge verdict={result.report.verdict} />
                </CardHeader>
                <CardContent className="space-y-3">
                  <p className="text-sm text-muted-foreground">
                    Confidence: {Math.round(result.report.confidence_score * 100)}%
                  </p>
                  <p className="text-sm leading-relaxed">{result.report.explanation}</p>
                </CardContent>
              </Card>

              {result.report.claims.length > 0 && (
                <Card>
                  <CardHeader>
                    <CardTitle>Extracted claims</CardTitle>
                  </CardHeader>
                  <CardContent className="space-y-4">
                    {result.report.claims.map((claim, i) => {
                      const Icon = ASSESSMENT_ICON[claim.assessment];
                      return (
                        <div key={i}>
                          {i > 0 && <Separator className="mb-4" />}
                          <div className="flex gap-3">
                            <Icon className={`mt-0.5 size-4 shrink-0 ${ASSESSMENT_COLOR[claim.assessment]}`} />
                            <div className="space-y-1">
                              <p className="text-sm font-medium">{claim.text}</p>
                              <p className={`text-xs font-medium capitalize ${ASSESSMENT_COLOR[claim.assessment]}`}>
                                {claim.assessment}
                              </p>
                              <p className="text-sm text-muted-foreground">{claim.reasoning}</p>
                            </div>
                          </div>
                        </div>
                      );
                    })}
                  </CardContent>
                </Card>
              )}

              {result.report.sources.length > 0 && (
                <Card>
                  <CardHeader>
                    <CardTitle>Sources</CardTitle>
                  </CardHeader>
                  <CardContent className="space-y-2">
                    {result.report.sources.map((source, i) => (
                      <a
                        key={i}
                        href={source.url}
                        target="_blank"
                        rel="noreferrer"
                        className="block truncate text-sm text-primary underline-offset-4 hover:underline"
                      >
                        {source.title || source.url}
                      </a>
                    ))}
                  </CardContent>
                </Card>
              )}
            </>
          )}
        </>
      )}
    </div>
  );
}
