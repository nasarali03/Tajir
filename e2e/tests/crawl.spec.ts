import { test, expect } from "@playwright/test";
import { login, watchProblems } from "./helpers";

const ROUTES = {
  super: ["/super-admin", "/super-admin/tenants", "/super-admin/tenants/create", "/super-admin/subscriptions", "/super-admin/logs", "/super-admin/settings"],
  owner: ["/dashboard", "/dashboard/workers", "/dashboard/products", "/dashboard/customers", "/dashboard/bills", "/dashboard/stock-in", "/dashboard/reports", "/dashboard/settings"],
  worker: ["/app/billing", "/app/bills", "/app/stock-in"],
} as const;

for (const [who, routes] of Object.entries(ROUTES) as [keyof typeof ROUTES, readonly string[]][]) {
  test(`${who}: every page loads without errors`, async ({ page }) => {
    const w = watchProblems(page);
    await login(page, who);
    for (const r of routes) {
      await page.goto(r);
      await page.waitForLoadState("networkidle");
      await expect(page.locator("body")).not.toContainText(/This page didn't load|Something went wrong/i);
      await expect(page).toHaveURL(new RegExp(r.replace(/\//g, "\\/") + "$"));
    }
    w.expectNone();
  });
}

test("route guards: anonymous and wrong-role users are redirected", async ({ page }) => {
  await page.goto("/dashboard");
  await expect(page).toHaveURL(/\/login/);
  await login(page, "worker");
  await page.goto("/super-admin");
  await expect(page).not.toHaveURL(/super-admin/);
  await page.goto("/dashboard");
  await expect(page).not.toHaveURL(/\/dashboard$/);
});

test("bad credentials show an error and stay on login", async ({ page }) => {
  await page.goto("/login");
  await page.getByLabel("Email").fill("owner1@demo.test");
  await page.getByLabel("Password", { exact: true }).fill("wrong-password");
  await page.getByRole("button", { name: /sign in/i }).click();
  await expect(page.getByText(/unable to log in|invalid credentials/i)).toBeVisible();
  await expect(page).toHaveURL(/\/login/);
});
