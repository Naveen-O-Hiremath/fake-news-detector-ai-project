import { z } from "zod";

export const loginSchema = z.object({
  email: z.string().email("Enter a valid email address"),
  password: z.string().min(1, "Password is required"),
});
export type LoginInput = z.infer<typeof loginSchema>;

export const registerSchema = z.object({
  full_name: z.string().min(1, "Name is required").max(255),
  email: z.string().email("Enter a valid email address"),
  password: z
    .string()
    .min(8, "Password must be at least 8 characters")
    .max(128, "Password must be under 128 characters"),
});
export type RegisterInput = z.infer<typeof registerSchema>;

export const submitTextArticleSchema = z.object({
  text: z
    .string()
    .min(20, "Enter at least 20 characters of text to analyze")
    .max(20000, "Text must be under 20,000 characters"),
});
export type SubmitTextArticleInput = z.infer<typeof submitTextArticleSchema>;

export const submitUrlArticleSchema = z.object({
  url: z.string().url("Enter a valid URL, e.g. https://example.com/article"),
});
export type SubmitUrlArticleInput = z.infer<typeof submitUrlArticleSchema>;
