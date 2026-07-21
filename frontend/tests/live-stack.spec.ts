import { expect, test } from "@playwright/test";

/**
 * Exercises the real login -> dashboard -> admin users flow against a live
 * backend (not mocked). Requires the docker compose stack to be running
 * with a user seeded at e2e@example.com / e2e-test-pass (role: admin) —
 * this is a manual verification spec, not part of the default CI run.
 */
test("logs in against the live backend and reaches the dashboard", async ({ page }) => {
  // Each Playwright test gets a fresh, isolated browser context, so
  // localStorage already starts empty — no need to clear it (and doing so
  // via addInitScript would re-run on every subsequent navigation in this
  // test, wiping the token right after login).
  await page.goto("/login");

  await page.getByLabel("Email").fill("e2e@example.com");
  await page.getByLabel("Password").fill("e2e-test-pass");
  await page.getByRole("button", { name: "Sign in" }).click();

  await expect(page).toHaveURL(/\/dashboard$/, { timeout: 10_000 });
  await expect(page.getByRole("heading", { name: "Overview" })).toBeVisible();

  await page.goto("/dashboard/admin/users");
  await expect(page.getByText("e2e@example.com")).toBeVisible({ timeout: 10_000 });
  await expect(page.getByText("admin", { exact: true }).first()).toBeVisible();
});
