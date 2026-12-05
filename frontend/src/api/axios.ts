import axios, { type AxiosInstance } from "axios";

const envBase = (import.meta.env.VITE_API_URL as string | undefined)?.replace(/\/$/, "");
const apiRoot = envBase || "";

// Postman collection uses /api/accounts as base path
export const api = axios.create({
  baseURL: apiRoot ? `${apiRoot}/api/accounts` : "/api/accounts",
});

export const customersApi = axios.create({
  baseURL: apiRoot ? `${apiRoot}/api/customers` : "/api/customers",
});

export const inventoryApi = axios.create({
  baseURL: apiRoot ? `${apiRoot}/api/inventory` : "/api/inventory",
});

export const billingApi = axios.create({
  baseURL: apiRoot ? `${apiRoot}/api/billing` : "/api/billing",
});

export const reportsApi = axios.create({
  baseURL: apiRoot ? `${apiRoot}/api/reports/reports` : "/api/reports/reports",
});

let refreshing: Promise<string | null> | null = null;

async function tryRefresh(accountsBase: string): Promise<string | null> {
  if (typeof window === "undefined") return null;
  const refresh = localStorage.getItem("refresh_token");
  if (!refresh) return null;
  if (!refreshing) {
    refreshing = axios
      .post(`${accountsBase}/refresh/`, { refresh })
      .then((r) => {
        const access = r.data?.access as string | undefined;
        if (access) {
          localStorage.setItem("access_token", access);
          return access;
        }
        return null;
      })
      .catch(() => null)
      .finally(() => {
        refreshing = null;
      });
  }
  return refreshing;
}

function attachAuthInterceptors(client: AxiosInstance, accountsBase: string) {
  client.interceptors.request.use((config) => {
    if (typeof window !== "undefined") {
      const token = localStorage.getItem("access_token");
      if (token) {
        config.headers = config.headers ?? {};
        (config.headers as Record<string, string>).Authorization = `Bearer ${token}`;
      }
    }
    return config;
  });

  client.interceptors.response.use(
    (r) => r,
    async (error) => {
      const original = error?.config;
      if (error?.response?.status === 401 && original && !original._retry) {
        original._retry = true;
        const newToken = await tryRefresh(accountsBase);
        if (newToken) {
          original.headers = original.headers ?? {};
          original.headers.Authorization = `Bearer ${newToken}`;
          return client(original);
        }
        if (typeof window !== "undefined") {
          localStorage.removeItem("access_token");
          localStorage.removeItem("refresh_token");
          localStorage.removeItem("user_role");
          localStorage.removeItem("user_profile");
        }
      }
      return Promise.reject(error);
    },
  );
}

const accountsBase = api.defaults.baseURL as string;
attachAuthInterceptors(api, accountsBase);
attachAuthInterceptors(customersApi, accountsBase);
attachAuthInterceptors(inventoryApi, accountsBase);
attachAuthInterceptors(billingApi, accountsBase);
attachAuthInterceptors(reportsApi, accountsBase);

export default api;
