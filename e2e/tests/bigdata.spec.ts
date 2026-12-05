import { test, expect } from "@playwright/test";
import { PASSWORD, watchProblems } from "./helpers";

// Requires: manage.py seed_demo --start 50 --tenants 1 --products 3000 --customers 3000 --bills 6000
const BIG = { owner: "owner50@demo.test", worker: "worker50_1@demo.test" };
const BUDGET_MS = 8_000; // a page must be usable within this on a large tenant

async function loginAs(page: import("@playwright/test").Page, email: string, home: RegExp) {
  await page.goto("/login");
  await page.getByLabel("Email").fill(email);
  await page.getByLabel("Password", { exact: true }).fill(PASSWORD);
  await page.getByRole("button", { name: /sign in/i }).click();
  await page.waitForURL(home);
}

for (const [path, rows, lastRecord] of [
  ["/dashboard/products", 3000, "Product 50-2999"],
  ["/dashboard/customers", 3000, "Customer 50-2999"],
  ["/dashboard/bills", 6000, "BILL-"],
] as const) {
  test(`owner ${path} stays usable with ${rows} records`, async ({ page }) => {
    const w = watchProblems(page);
    await loginAs(page, BIG.owner, /\/dashboard/);
    const t0 = Date.now();
    await page.goto(path);
    // Real data (not skeleton rows): wait for a seeded record's text to appear.
    await expect(page.locator("tbody")).toContainText(/(Product|Customer) 50-|BILL-/, { timeout: BUDGET_MS });
    await page.waitForLoadState("networkidle");
    const ms = Date.now() - t0;
    const rendered = await page.locator("tbody tr").count();
    console.log(`${path}: data ready after ${ms}ms, ${rendered} rows in DOM`);
    expect(ms).toBeLessThan(BUDGET_MS);
    // The DOM is windowed (200 rows), but every API page must still be reachable via search / "Show more".
    expect(rendered).toBeGreaterThan(100);
    expect(rendered).toBeLessThanOrEqual(201);
    await expect(page.getByText(/Show more \((\d+) remaining\)/)).toBeVisible();
    if (path !== "/dashboard/bills") {
      await page.getByPlaceholder(/search/i).first().fill(lastRecord);
      await expect(page.locator("tbody")).toContainText(lastRecord); // record from the LAST api page
    }
    // UI must still respond: typing in search should not freeze the tab
    const t1 = Date.now();
    await page.getByPlaceholder(/search/i).first().fill("99");
    await page.waitForTimeout(300);
    expect(Date.now() - t1).toBeLessThan(3000);
    w.expectNone();
  });
}

test("worker billing screen: search stays responsive with 3000 products/customers", async ({ page }) => {
  const w = watchProblems(page);
  await loginAs(page, BIG.worker, /\/app/);
  const t0 = Date.now();
  await page.goto("/app/billing");
  await page.getByPlaceholder(/search customer/i).fill("Customer 50-12");
  await expect(page.getByRole("button", { name: /Customer 50-12/ }).first()).toBeVisible({ timeout: BUDGET_MS });
  console.log(`billing: customer search ready after ${Date.now() - t0}ms`);
  await page.getByRole("button", { name: /Customer 50-12/ }).first().click();
  const t1 = Date.now();
  await page.getByPlaceholder(/search product/i).fill("Product 50-7");
  await expect(page.getByRole("button", { name: /Product 50-7/ }).first()).toBeVisible({ timeout: BUDGET_MS });
  console.log(`billing: product search took ${Date.now() - t1}ms`);
  w.expectNone();
});
