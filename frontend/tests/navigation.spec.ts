import { expect, test } from "@playwright/test";

test.describe("route guarding", () => {
  test.beforeEach(async ({ page }) => {
    // Ensure a clean, unauthenticated session for each test.
    await page.addInitScript(() => window.localStorage.clear());
  });

  test("redirects unauthenticated visitors from the root to /login", async ({ page }) => {
    await page.goto("/");
    await expect(page).toHaveURL(/\/login$/);
  });

  test("redirects unauthenticated visitors away from /dashboard", async ({ page }) => {
    await page.goto("/dashboard");
    await expect(page).toHaveURL(/\/login$/);
  });
});
