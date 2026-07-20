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

export type Verdict =
  | "true"
  | "mostly_true"
  | "mixed"
  | "mostly_false"
  | "false"
  | "unverifiable";
