"use client";

import { zodResolver } from "@hookform/resolvers/zod";
import { FileText, Link as LinkIcon, Newspaper, Upload } from "lucide-react";
import Link from "next/link";
import { useCallback, useEffect, useState } from "react";
import { useForm } from "react-hook-form";
import { toast } from "sonner";

import { ArticleStatusBadge } from "@/components/dashboard/article-status-badge";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { Skeleton } from "@/components/ui/skeleton";
import { Table, TableBody, TableCell, TableHead, TableHeader, TableRow } from "@/components/ui/table";
import { Tabs, TabsContent, TabsList, TabsTrigger } from "@/components/ui/tabs";
import { Textarea } from "@/components/ui/textarea";
import { apiClient } from "@/lib/api-client";
import { extractApiErrorMessage } from "@/lib/auth-actions";
import {
  submitTextArticleSchema,
  submitUrlArticleSchema,
  type SubmitTextArticleInput,
  type SubmitUrlArticleInput,
} from "@/lib/validations";
import type { ArticleListResponse, ArticleResponse } from "@/types/api";

const MAX_UPLOAD_BYTES = 15 * 1024 * 1024;
const ACCEPTED_UPLOAD_TYPES = "image/png,image/jpeg,image/webp,application/pdf";

export default function ArticlesPage() {
  const [articles, setArticles] = useState<ArticleResponse[] | null>(null);
  const [listError, setListError] = useState<string | null>(null);

  const loadArticles = useCallback(() => {
    apiClient
      .get<ArticleListResponse>("/articles")
      .then((res) => setArticles(res.data.items))
      .catch((err) => {
        const message = extractApiErrorMessage(err, "Could not load your articles");
        setListError(message);
        toast.error(message);
      });
  }, []);

  useEffect(() => {
    loadArticles();
  }, [loadArticles]);

  function handleSubmitted(article: ArticleResponse) {
    setArticles((prev) => (prev ? [article, ...prev] : [article]));
    toast.success("Submitted — analysis is running in the background.");
  }

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-semibold tracking-tight">Articles</h1>
        <p className="text-sm text-muted-foreground">
          Submit text, a URL, or an image/PDF attachment for AI-powered fact-checking.
        </p>
      </div>

      <Card>
        <CardHeader>
          <CardTitle>New submission</CardTitle>
        </CardHeader>
        <CardContent>
          <Tabs defaultValue="text">
            <TabsList>
              <TabsTrigger value="text">
                <FileText className="size-4" data-icon="inline-start" />
                Text
              </TabsTrigger>
              <TabsTrigger value="url">
                <LinkIcon className="size-4" data-icon="inline-start" />
                URL
              </TabsTrigger>
              <TabsTrigger value="upload">
                <Upload className="size-4" data-icon="inline-start" />
                Upload
              </TabsTrigger>
            </TabsList>
            <TabsContent value="text" className="pt-4">
              <TextSubmitForm onSubmitted={handleSubmitted} />
            </TabsContent>
            <TabsContent value="url" className="pt-4">
              <UrlSubmitForm onSubmitted={handleSubmitted} />
            </TabsContent>
            <TabsContent value="upload" className="pt-4">
              <UploadSubmitForm onSubmitted={handleSubmitted} />
            </TabsContent>
          </Tabs>
        </CardContent>
      </Card>

      <Card>
        <CardHeader>
          <CardTitle>Your submissions</CardTitle>
        </CardHeader>
        <CardContent>
          {listError && (
            <div className="flex flex-col items-center gap-2 py-10 text-center text-muted-foreground">
              <p className="text-sm font-medium text-foreground">{listError}</p>
            </div>
          )}
          {!listError && !articles && (
            <div className="space-y-2">
              {Array.from({ length: 3 }).map((_, i) => (
                <Skeleton key={i} className="h-10 w-full" />
              ))}
            </div>
          )}
          {articles && articles.length === 0 && (
            <div className="flex flex-col items-center gap-2 py-10 text-center text-muted-foreground">
              <Newspaper className="size-8" />
              <p className="text-sm">No articles submitted yet.</p>
            </div>
          )}
          {articles && articles.length > 0 && (
            <Table>
              <TableHeader>
                <TableRow>
                  <TableHead>Source</TableHead>
                  <TableHead>Status</TableHead>
                  <TableHead>Submitted</TableHead>
                  <TableHead className="text-right">&nbsp;</TableHead>
                </TableRow>
              </TableHeader>
              <TableBody>
                {articles.map((article) => (
                  <TableRow key={article.id}>
                    <TableCell className="font-medium capitalize">
                      {article.source_type}
                      {article.source_url && (
                        <span className="ml-2 truncate text-xs font-normal text-muted-foreground">
                          {article.source_url}
                        </span>
                      )}
                    </TableCell>
                    <TableCell>
                      <ArticleStatusBadge status={article.status} />
                    </TableCell>
                    <TableCell className="text-muted-foreground">
                      {new Date(article.created_at).toLocaleString()}
                    </TableCell>
                    <TableCell className="text-right">
                      <Button
                        variant="outline"
                        size="sm"
                        nativeButton={false}
                        render={<Link href={`/dashboard/articles/${article.id}`} />}
                      >
                        View
                      </Button>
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

function TextSubmitForm({ onSubmitted }: { onSubmitted: (article: ArticleResponse) => void }) {
  const {
    register,
    handleSubmit,
    reset,
    formState: { errors, isSubmitting },
  } = useForm<SubmitTextArticleInput>({ resolver: zodResolver(submitTextArticleSchema) });

  async function onSubmit(values: SubmitTextArticleInput) {
    try {
      const { data } = await apiClient.post<ArticleResponse>("/articles/text", values);
      onSubmitted(data);
      reset();
    } catch (error) {
      toast.error(extractApiErrorMessage(error, "Could not submit the article"));
    }
  }

  return (
    <form onSubmit={handleSubmit(onSubmit)} className="space-y-4" noValidate>
      <div className="space-y-2">
        <Label htmlFor="text">Article text</Label>
        <Textarea
          id="text"
          rows={6}
          placeholder="Paste the claim or article text you want fact-checked…"
          {...register("text")}
        />
        {errors.text && <p className="text-sm text-destructive">{errors.text.message}</p>}
      </div>
      <Button type="submit" disabled={isSubmitting}>
        {isSubmitting ? "Submitting…" : "Analyze text"}
      </Button>
    </form>
  );
}

function UrlSubmitForm({ onSubmitted }: { onSubmitted: (article: ArticleResponse) => void }) {
  const {
    register,
    handleSubmit,
    reset,
    formState: { errors, isSubmitting },
  } = useForm<SubmitUrlArticleInput>({ resolver: zodResolver(submitUrlArticleSchema) });

  async function onSubmit(values: SubmitUrlArticleInput) {
    try {
      const { data } = await apiClient.post<ArticleResponse>("/articles/url", values);
      onSubmitted(data);
      reset();
    } catch (error) {
      toast.error(extractApiErrorMessage(error, "Could not fetch and submit that URL"));
    }
  }

  return (
    <form onSubmit={handleSubmit(onSubmit)} className="space-y-4" noValidate>
      <div className="space-y-2">
        <Label htmlFor="url">Article URL</Label>
        <Input id="url" type="url" placeholder="https://example.com/news/article" {...register("url")} />
        {errors.url && <p className="text-sm text-destructive">{errors.url.message}</p>}
      </div>
      <Button type="submit" disabled={isSubmitting}>
        {isSubmitting ? "Fetching…" : "Analyze URL"}
      </Button>
    </form>
  );
}

function UploadSubmitForm({ onSubmitted }: { onSubmitted: (article: ArticleResponse) => void }) {
  const [file, setFile] = useState<File | null>(null);
  const [fileError, setFileError] = useState<string | null>(null);
  const [isSubmitting, setIsSubmitting] = useState(false);

  async function onSubmit(event: React.FormEvent) {
    event.preventDefault();
    if (!file) {
      setFileError("Choose an image or PDF to analyze");
      return;
    }
    if (file.size > MAX_UPLOAD_BYTES) {
      setFileError("File must be under 15MB");
      return;
    }
    setFileError(null);
    setIsSubmitting(true);
    try {
      const formData = new FormData();
      formData.append("file", file);
      const { data } = await apiClient.post<ArticleResponse>("/articles/upload", formData, {
        headers: { "Content-Type": undefined },
      });
      onSubmitted(data);
      setFile(null);
    } catch (error) {
      toast.error(extractApiErrorMessage(error, "Could not analyze that file"));
    } finally {
      setIsSubmitting(false);
    }
  }

  return (
    <form onSubmit={onSubmit} className="space-y-4" noValidate>
      <div className="space-y-2">
        <Label htmlFor="file">Image or PDF</Label>
        <Input
          id="file"
          type="file"
          accept={ACCEPTED_UPLOAD_TYPES}
          onChange={(e) => {
            setFile(e.target.files?.[0] ?? null);
            setFileError(null);
          }}
        />
        <p className="text-xs text-muted-foreground">
          PNG, JPEG, WEBP, or PDF, up to 15MB. Text is extracted via OCR before analysis.
        </p>
        {fileError && <p className="text-sm text-destructive">{fileError}</p>}
      </div>
      <Button type="submit" disabled={isSubmitting || !file}>
        {isSubmitting ? "Uploading…" : "Analyze attachment"}
      </Button>
    </form>
  );
}
