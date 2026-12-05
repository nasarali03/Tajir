import { test, expect } from "@playwright/test";
import { apiAs, login, USERS, watchProblems } from "./helpers";

const uniq = () => Date.now().toString().slice(-8);

test("worker creates a bill: stock, customer balance and bill list update", async ({ page, request }) => {
  const w = watchProblems(page);
  const owner = await apiAs(request, USERS.owner.email);
  const before = await owner.get("/api/inventory/products/?search=&page_size=100");
  const product = before.results.find((p: { stock_quantity: number }) => p.stock_quantity > 5);
  const custBefore = (await owner.get("/api/customers/?page_size=100")).results[0];

  await login(page, "worker");
  await page.goto("/app/billing");
  await page.getByPlaceholder(/search customer/i).fill(custBefore.name);
  await page.getByRole("button", { name: new RegExp(custBefore.name) }).first().click();
  await page.getByPlaceholder(/search product/i).fill(product.name);
  await page.getByRole("button", { name: new RegExp(product.name) }).first().click();
  await page.getByRole("button", { name: /^carton$/i }).first().click();
  await page.getByRole("button", { name: /confirm bill/i }).click();
  await expect(page.getByText("Bill Confirmed!")).toBeVisible();

  const after = await owner.get(`/api/inventory/products/${product.id}/`);
  expect(after.stock_quantity).toBe(product.stock_quantity - 1);
  const custAfter = await owner.get(`/api/customers/${custBefore.id}/`);
  expect(Number(custAfter.outstanding_balance)).toBe(Number(custBefore.outstanding_balance) + Number(product.sell_price_per_carton));

  await page.goto("/app/bills");
  await page.waitForLoadState("networkidle");
  await expect(page.locator("body")).toContainText(custBefore.name);
  w.expectNone();
});

test("owner adds a product, customer and worker through the UI", async ({ page, request }) => {
  const w = watchProblems(page);
  const id = uniq();
  await login(page, "owner");

  await page.goto("/dashboard/products");
  await page.getByRole("button", { name: /^add product|new product|^add$/i }).first().click().catch(async () => {
    await page.getByRole("button").filter({ hasText: /product/i }).first().click();
  });
  await page.getByLabel("Product Name").fill(`E2E Rice ${id}`);
  await page.getByLabel("Category").fill("Rice");
  await page.getByLabel(/Buy Price/).fill("80");
  await page.getByLabel(/Sell Price/).fill("100");
  await page.getByLabel(/Initial Stock/).fill("25");
  await page.getByRole("button", { name: "Create Product" }).click();
  await expect(page.getByText("Product created")).toBeVisible();
  await expect(page.getByText(`E2E Rice ${id}`)).toBeVisible();

  await page.goto("/dashboard/customers");
  await page.getByRole("button", { name: "Add Customer" }).first().click();
  await page.getByLabel("Name").fill(`E2E Customer ${id}`);
  await page.getByLabel("Phone").fill(`0399${id}`);
  await page.getByLabel("Credit Limit (PKR)").fill("10000");
  await page.getByRole("dialog").getByRole("button", { name: "Add Customer" }).click();
  await expect(page.getByText("Customer added")).toBeVisible();

  await page.goto("/dashboard/workers");
  await page.getByRole("button", { name: /add worker/i }).click();
  await page.getByLabel("First Name").fill("E2E");
  await page.getByLabel("Last Name").fill("Worker");
  await page.getByLabel("Email").fill(`e2e${id}@demo.test`);
  await page.getByLabel("Username").fill(`e2e${id}`);
  await page.getByLabel("Phone").fill("03001234567");
  await page.getByLabel("Password", { exact: true }).fill("Passw0rd!demo");
  await page.getByLabel("Confirm Password").fill("Passw0rd!demo");
  await page.getByRole("button", { name: "Create Worker" }).click();
  await expect(page.getByText("Worker created successfully")).toBeVisible();

  const owner = await apiAs(request, USERS.owner.email);
  const users = await owner.get("/api/accounts/users/");
  const created = users.users.find((u: { username: string }) => u.username === `e2e${id}`);
  expect(created.role).toBe("user");
  w.expectNone();
});

test("owner records stock in and a customer payment", async ({ page, request }) => {
  const w = watchProblems(page);
  const owner = await apiAs(request, USERS.owner.email);
  const product = (await owner.get("/api/inventory/products/?page_size=100")).results[0];
  const debtor = (await owner.get("/api/customers/?page_size=100")).results.find((c: { outstanding_balance: string }) => Number(c.outstanding_balance) > 0);

  await login(page, "owner");
  await page.goto("/dashboard/stock-in");
  await page.locator("select").first().selectOption(String(product.id));
  await page.getByLabel("Quantity").fill("7");
  await page.getByLabel(/Cost per unit/).fill("80");
  await page.getByRole("button", { name: "Record Stock In" }).click();
  await expect(page.getByText("Stock recorded successfully")).toBeVisible();
  const after = await owner.get(`/api/inventory/products/${product.id}/`);
  expect(after.stock_quantity).toBe(product.stock_quantity + 7);

  await page.goto("/dashboard/customers");
  await page.getByRole("row", { name: new RegExp(debtor.name) }).getByRole("button", { name: /pay|payment/i }).click();
  await page.getByLabel("Amount (PKR)").fill("100");
  await page.getByRole("button", { name: "Record Payment" }).click();
  await expect(page.getByText("Payment recorded")).toBeVisible();
  const c = await owner.get(`/api/customers/${debtor.id}/`);
  expect(Number(c.outstanding_balance)).toBe(Number(debtor.outstanding_balance) - 100);
  w.expectNone();
});

test("super admin creates a tenant, and its admin can log in", async ({ page }) => {
  const w = watchProblems(page);
  const id = uniq();
  await login(page, "super");
  await page.goto("/super-admin/tenants/create");
  await page.getByLabel("Business Name").fill(`E2E Traders ${id}`);
  await page.getByLabel("Slug").fill(`e2e-traders-${id}`);
  await page.getByLabel("First Name").fill("Tee");
  await page.getByLabel("Last Name").fill("Admin");
  await page.getByLabel("Email").fill(`tenant${id}@demo.test`);
  await page.getByLabel("Phone Number").fill("+923001234567");
  await page.getByLabel("Password", { exact: true }).fill("Passw0rd!demo");
  await page.getByLabel("Confirm Password").fill("Passw0rd!demo");
  await page.getByRole("button", { name: /create tenant/i }).click();
  await expect(page.getByRole("button", { name: "View Tenants" })).toBeVisible();

  await page.evaluate(() => localStorage.clear());
  await page.goto("/login");
  await page.getByLabel("Email").fill(`tenant${id}@demo.test`);
  await page.getByLabel("Password", { exact: true }).fill("Passw0rd!demo");
  await page.getByRole("button", { name: /sign in/i }).click();
  await page.waitForURL(/\/dashboard/);
  w.expectNone();
});

test("session survives an expired access token (refresh flow)", async ({ page }) => {
  await login(page, "owner");
  await page.evaluate(() => localStorage.setItem("access_token", "expired.invalid.token"));
  await page.goto("/dashboard/products");
  await page.waitForLoadState("networkidle");
  await expect(page).toHaveURL(/\/dashboard\/products/);
  await expect(page.locator("table, [role=table]").first()).toBeVisible();
});

test("logout clears the session", async ({ page }) => {
  await login(page, "owner");
  await page.getByRole("button", { name: /sign out/i }).click();
  await page.waitForURL(/\/login/);
  await page.goto("/dashboard");
  await expect(page).toHaveURL(/\/login/);
});
