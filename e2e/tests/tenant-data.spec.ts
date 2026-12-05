import { test, expect } from "@playwright/test";
import { apiAs, login, USERS, watchProblems } from "./helpers";

test("owner dashboard shows this tenant's real numbers (no mock data)", async ({ page, request }) => {
  const w = watchProblems(page);
  const owner = await apiAs(request, USERS.owner.email);
  const dash = await owner.get("/api/dashboard/tenant-admin/");
  await login(page, "owner");
  await page.waitForLoadState("networkidle");
  const body = page.locator("body");
  await expect(body).toContainText(`Owner`); // greeting uses the logged-in user's first name
  await expect(body).not.toContainText("Ahmed");
  // every worker from the API is listed in "Per-Worker Performance"
  for (const wp of dash.worker_performance) await expect(body).toContainText(wp.name);
  // recent sale customers come from the API
  await expect(body).toContainText(dash.sales_feed[0].customer_name);
  w.expectNone();
});

test("reports page totals match the API, not random numbers", async ({ page, request }) => {
  const w = watchProblems(page);
  const owner = await apiAs(request, USERS.owner.email);
  const sum = await owner.get("/api/reports/reports/sales_summary/?period=week");
  const bills = sum.data.reduce((s: number, d: { bill_count: number }) => s + d.bill_count, 0);
  await login(page, "owner");
  await page.goto("/dashboard/reports");
  await page.waitForLoadState("networkidle");
  await expect(page.getByText("Total Bills").locator("xpath=following-sibling::div")).toHaveText(String(bills));
  // switching period refetches and stays consistent
  await page.getByRole("button", { name: "Today" }).click();
  const day = await owner.get("/api/reports/reports/sales_summary/?period=day");
  const todayBills = day.data.reduce((s: number, d: { bill_count: number }) => s + d.bill_count, 0);
  await expect(page.getByText("Total Bills").locator("xpath=following-sibling::div")).toHaveText(String(todayBills));
  w.expectNone();
});

test("correction workflow: worker requests, owner approves in the UI", async ({ page, request }) => {
  const w = watchProblems(page);
  const worker = await apiAs(request, USERS.worker.email);
  const owner = await apiAs(request, USERS.owner.email);
  const cust = (await owner.get("/api/customers/?page_size=1")).results[0];
  const prod = (await owner.get("/api/inventory/products/?page_size=100")).results.find((p: { stock_quantity: number }) => p.stock_quantity > 3);
  const bill = await worker.post("/api/billing/bills/", { customer: cust.id, items: [{ product: prod.id, quantity: 1, unit_type: "carton" }] });
  await worker.post(`/api/billing/bills/${bill.id}/correction-request/`, { notes: "wrong quantity" });

  await login(page, "owner");
  await page.goto("/dashboard/bills");
  await page.getByPlaceholder(/search bills/i).fill(`BILL-${bill.id}`);
  await page.getByRole("row", { name: new RegExp(`BILL-${bill.id}\\b`) }).click();
  await page.getByRole("button", { name: "Approve Correction" }).click();
  await expect(page.getByText("Correction approved")).toBeVisible();
  expect((await owner.get(`/api/billing/bills/${bill.id}/`)).status).toBe("corrected");
  w.expectNone();
});
