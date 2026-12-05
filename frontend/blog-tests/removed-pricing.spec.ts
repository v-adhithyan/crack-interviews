import { expect, test } from "@playwright/test";

test("the public site no longer links to or serves the pricing page", async ({ page, baseURL }) => {
  await page.route("**/*", (route) =>
    new URL(route.request().url()).origin === baseURL ? route.continue() : route.abort(),
  );

  expect((await page.goto("/"))?.status()).toBe(200);
  await expect(page.locator('a[href="/pricing/"]')).toHaveCount(0);
  expect((await page.goto("/pricing/"))?.status()).toBe(404);
  await expect(page).toHaveURL("/pricing/");
});
