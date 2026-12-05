import { expect, type Page } from "@playwright/test";

export const PASSWORD = "Passw0rd!demo";
export const USERS = {
  super: { email: "super@demo.test", home: "/super-admin" },
  owner: { email: "owner1@demo.test", home: "/dashboard" },
  worker: { email: "worker1_1@demo.test", home: "/app" },
} as const;

export async function login(page: Page, who: keyof typeof USERS) {
  await page.goto("/login");
  await page.getByLabel("Email").fill(USERS[who].email);
  await page.getByLabel("Password", { exact: true }).fill(PASSWORD);
  await page.getByRole("button", { name: /sign in/i }).click();
  await page.waitForURL(new RegExp(`${USERS[who].home}`));
}

/** Collects problems a user would hit: uncaught exceptions, 5xx and failed API calls. */
export function watchProblems(page: Page) {
  const problems: string[] = [];
  page.on("pageerror", (e) => problems.push(`pageerror: ${e.message}`));
  page.on("response", (r) => {
    if (r.url().includes("/api/") && r.status() >= 500) problems.push(`${r.status()} ${r.request().method()} ${r.url()}`);
  });
  page.on("requestfailed", (r) => {
    if (r.url().includes("/api/")) problems.push(`failed ${r.method()} ${r.url()} ${r.failure()?.errorText}`);
  });
  return {
    expectNone: () => expect(problems, problems.join("\n")).toEqual([]),
    problems,
  };
}

const API = process.env.E2E_API_URL ?? "http://127.0.0.1:8000";

/** Direct API client used to assert on server state after a UI action. */
export async function apiAs(request: import("@playwright/test").APIRequestContext, email: string) {
  const r = await request.post(`${API}/api/accounts/login/`, { data: { email, password: PASSWORD } });
  const { access } = await r.json();
  const headers = { Authorization: `Bearer ${access}` };
  return {
    get: async (path: string) => (await request.get(`${API}${path}`, { headers })).json(),
    post: async (path: string, data: unknown) => (await request.post(`${API}${path}`, { headers, data })).json(),
  };
}
