import { expect, test } from "@playwright/test";

test("theme toggle switches between light and dark mode", async ({ page }) => {
  await page.goto("/login");

  const toggle = page.getByRole("button", { name: "Toggle theme" });
  await expect(toggle).toBeVisible();

  const htmlClassBefore = await page.locator("html").getAttribute("class");
  await toggle.click();
  await expect(page.locator("html")).not.toHaveClass(htmlClassBefore ?? "");
});
