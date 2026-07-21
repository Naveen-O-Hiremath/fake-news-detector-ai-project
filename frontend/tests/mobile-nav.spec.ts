import { expect, test } from "@playwright/test";

test.describe("mobile navigation", () => {
  test.use({ viewport: { width: 390, height: 844 } });

  test("desktop sidebar is hidden and a menu trigger opens the mobile nav", async ({
    page,
  }) => {
    const email = `mobilenav-${Date.now()}@example.com`;

    await page.goto("/register");
    await page.getByLabel("Full name").fill("Mobile Nav Test");
    await page.getByLabel("Email").fill(email);
    await page.getByLabel("Password").fill("mobile-nav-pass");
    await page.getByRole("button", { name: "Create account" }).click();
    await expect(page).toHaveURL(/\/login$/, { timeout: 10_000 });

    await page.getByLabel("Email").fill(email);
    await page.getByLabel("Password").fill("mobile-nav-pass");
    await page.getByRole("button", { name: "Sign in" }).click();
    await expect(page).toHaveURL(/\/dashboard$/, { timeout: 10_000 });

    // The desktop <aside> sidebar must not be visible at mobile widths.
    await expect(page.locator("aside")).toBeHidden();

    const menuButton = page.getByRole("button", { name: "Open navigation menu" });
    await expect(menuButton).toBeVisible();
    await menuButton.click();

    const nav = page.getByRole("link", { name: "Articles" });
    await expect(nav).toBeVisible();

    await nav.click();
    await expect(page).toHaveURL(/\/dashboard\/articles$/);
    // Navigating should close the drawer.
    await expect(page.getByRole("link", { name: "Overview" })).toBeHidden();
  });
});
