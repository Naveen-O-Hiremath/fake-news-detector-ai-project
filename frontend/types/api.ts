/** Mirrors backend/src/app/api/schemas.py and domain/enums.py — kept in sync
 * by hand for now; a later phase can generate this from the OpenAPI schema. */

export type UserRole = "admin" | "analyst" | "editor" | "viewer";

export interface User {
  id: string;
  email: string;
  full_name: string;
  role: UserRole;
  is_active: boolean;
  is_verified: boolean;
  created_at: string;
}

export interface TokenResponse {
  access_token: string;
  refresh_token: string;
  token_type: "bearer";
}

export interface ApiError {
  error_code: string;
  message: string;
}

export type ArticleStatus = "pending" | "processing" | "verified" | "failed";

export type SourceType = "text" | "url" | "image" | "pdf";

export type Verdict =
  | "true"
  | "mostly_true"
  | "mixed"
  | "mostly_false"
  | "false"
  | "unverifiable";

export interface ArticleResponse {
  id: string;
  source_type: SourceType;
  source_url: string | null;
  language: string | null;
  status: ArticleStatus;
  error_message: string | null;
  created_at: string;
}

export interface ArticleListResponse {
  items: ArticleResponse[];
  total: number;
}

export interface ExtractedClaimResponse {
  text: string;
  assessment: "supported" | "unsupported" | "misleading" | "unverifiable";
  reasoning: string;
}

export interface EvidenceSourceResponse {
  url: string;
  title: string;
}

export interface VerificationReportResponse {
  verdict: Verdict;
  confidence_score: number;
  explanation: string;
  claims: ExtractedClaimResponse[];
  sources: EvidenceSourceResponse[];
  created_at: string;
}

export interface ArticleWithReportResponse {
  article: ArticleResponse;
  report: VerificationReportResponse | null;
}

export interface VerdictCountResponse {
  verdict: Verdict;
  count: number;
}

export interface DailyVolumeResponse {
  date: string;
  verified: number;
  flagged: number;
}

export interface DashboardStatsResponse {
  total_articles: number;
  verified_count: number;
  flagged_count: number;
  pending_count: number;
  verdict_distribution: VerdictCountResponse[];
  daily_volume: DailyVolumeResponse[];
}

export interface VerificationRecordResponse {
  article: ArticleResponse;
  report: VerificationReportResponse;
}

export interface VerificationListResponse {
  items: VerificationRecordResponse[];
  total: number;
}
