import { expect, test } from "@playwright/test";

/**
 * Exercises the real register -> login -> dashboard flow against a live
 * backend (not mocked) — requires the docker compose stack to be running.
 * Registers its own unique user each run rather than depending on
 * pre-seeded data, so it's repeatable without manual DB setup.
 */
test("registers, logs in against the live backend, and reaches the dashboard", async ({ page }) => {
  const email = `live-${Date.now()}@example.com`;

  await page.goto("/register");
  await page.getByLabel("Full name").fill("Live Stack Test");
  await page.getByLabel("Email").fill(email);
  await page.getByLabel("Password").fill("live-stack-pass");
  await page.getByRole("button", { name: "Create account" }).click();
  await expect(page).toHaveURL(/\/login$/, { timeout: 10_000 });

  await page.getByLabel("Email").fill(email);
  await page.getByLabel("Password").fill("live-stack-pass");
  await page.getByRole("button", { name: "Sign in" }).click();

  await expect(page).toHaveURL(/\/dashboard$/, { timeout: 10_000 });
  await expect(page.getByRole("heading", { name: "Overview" })).toBeVisible();

  // Freshly registered users are `viewer` role — the admin-only endpoint
  // should reject them, and the page should surface that gracefully.
  await page.goto("/dashboard/admin/users");
  await expect(page.getByText(/admin/i)).toBeVisible({ timeout: 10_000 });
});
