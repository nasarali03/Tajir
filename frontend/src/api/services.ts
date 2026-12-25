import { api, customersApi, inventoryApi, billingApi, reportsApi } from "./axios";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import type { AxiosInstance } from "axios";
import type { UserRole } from "@/lib/auth";

// ---------- Types ----------
export interface Profile {
  id: string | number;
  email?: string;
  username?: string;
  first_name?: string;
  last_name?: string;
  phone_number?: string;
  role?: string; // backend role: super_admin | tenant_admin | user | manager
  tenant?: { id: string | number; name?: string; slug?: string } | null;
  permissions?: Record<string, boolean>;
}

export interface ApiTenant {
  id: string | number;
  name: string;
  slug?: string;
  description?: string;
  is_active?: boolean;
  created_at?: string;
  // eslint-disable-next-line prettier/prettier
  admin?: { id: string | number; email: string; first_name?: string; last_name?: string; phone_number?: string };
  users_count?: number;
  permissions?: Array<{
    id: string | number;
    permission_name: string;
    permission_code: string;
    description?: string;
    is_active?: boolean;
  }>;
}

export interface ApiUser {
  id: string | number;
  username: string;
  first_name?: string;
  last_name?: string;
  phone?: string;
  role?: string;
  is_active?: boolean;
}

// ---------- Auth ----------
export async function loginRequest(email: string, password: string) {
  const { data } = await api.post("/login/", { email, password });
  return data as { access: string; refresh: string; user?: Profile };
}

export async function signupRequest(payload: {
  email: string;
  password: string;
  password_confirm: string;
  first_name: string;
  last_name: string;
  tenant_id: number | string;
}) {
  const { data } = await api.post("/signup/", payload);
  return data;
}

export async function logoutRequest() {
  try {
    // The backend blacklists the refresh token, so it must be sent.
    await api.post("/logout/", { refresh: localStorage.getItem("refresh_token") });
  } catch {
    /* ignore – we still clear local state */
  }
}

export async function refreshAccessToken(refresh: string) {
  const { data } = await api.post("/refresh/", { refresh });
  return data as { access: string };
}

export function useProfile(enabled = true) {
  return useQuery({
    queryKey: ["profile"],
    queryFn: async () => {
      const { data } = await api.get<Profile>("/profile/");
      return data;
    },
    enabled,
    staleTime: 60_000,
  });
}

export function backendRoleToAppRole(role?: string): UserRole {
  switch (role) {
    case "super_admin":
      return "super_admin";
    case "tenant_admin":
    case "owner":
      return "owner";
    case "manager":
      return "manager";
    default:
      return "worker";
  }
}

// ---------- Tenants (super admin) ----------
export function useTenants() {
  return useQuery({
    queryKey: ["tenants"],
    queryFn: async () => {
      const { data } = await api.get("/tenants/");
      // Accept either array or { results: [] }
      const list: ApiTenant[] = Array.isArray(data) ? data : (data.results ?? data.tenants ?? []);
      return list;
    },
  });
}

export function useTenant(id: string | number | null) {
  return useQuery({
    queryKey: ["tenant", id],
    queryFn: async () => {
      const { data } = await api.get<ApiTenant>(`/tenants/${id}/`);
      return data;
    },
    enabled: id != null,
  });
}

export interface CreateTenantPayload {
  tenant_name: string;
  tenant_slug: string;
  tenant_description?: string;
  admin_email: string;
  admin_first_name: string;
  admin_last_name: string;
  admin_password: string;
  admin_phone_number: string;
  permission_codes?: string[];
}

export function useCreateTenant() {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: async (payload: CreateTenantPayload) => {
      const { data } = await api.post("/tenants/create/", payload);
      return data;
    },
    onSuccess: () => {
      qc.invalidateQueries({ queryKey: ["tenants"] });
      qc.invalidateQueries({ queryKey: ["super-admin", "dashboard"] });
    },
  });
}

export function useUpdateTenant() {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: async ({ id, ...patch }: { id: string | number } & Partial<ApiTenant>) => {
      const { data } = await api.patch(`/tenants/${id}/update/`, patch);
      return data;
    },
    onSuccess: (_d, v) => {
      qc.invalidateQueries({ queryKey: ["super-admin", "dashboard"] });
      qc.invalidateQueries({ queryKey: ["tenants"] });
      qc.invalidateQueries({ queryKey: ["tenant", v.id] });
    },
  });
}

export function useDeactivateTenant() {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: async (id: string | number) => {
      await api.patch(`/tenants/${id}/deactivate/`);
      return id;
    },
    onSuccess: () => {
      qc.invalidateQueries({ queryKey: ["tenants"] });
      qc.invalidateQueries({ queryKey: ["super-admin", "dashboard"] });
    },
  });
}

export interface ApiPermission {
  id: string | number;
  code: string;
  name: string;
  description?: string;
  category?: string;
  category_display?: string;
  is_active?: boolean;
}

export function usePermissionsCatalog() {
  return useQuery({
    queryKey: ["permissions-catalog"],
    queryFn: async () => {
      const { data } = await api.get<ApiPermission[]>("/permissions/");
      return data;
    },
    staleTime: 5 * 60_000,
  });
}

export function useUpdateTenantPermissions() {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: async ({
      id,
      permission_codes,
    }: {
      id: string | number;
      permission_codes: string[];
    }) => {
      const { data } = await api.patch(`/tenants/${id}/permissions/update/`, { permission_codes });
      return data;
    },
    onSuccess: () => {
      qc.invalidateQueries({ queryKey: ["tenants"] });
      qc.invalidateQueries({ queryKey: ["super-admin", "dashboard"] });
    },
  });
}

// ---------- Super Admin Dashboard ----------
export function useSuperAdminDashboard() {
  return useQuery({
    queryKey: ["super-admin", "dashboard"],
    queryFn: async () => {
      const { data } = await api.get("/dashboard/super-admin/");
      return data as {
        stats: {
          total_tenants: number;
          active_tenants: number;
          trial_tenants: number;
          monthly_revenue: number;
          total_revenue: number;
        };
        recent_tenants: ApiTenant[];
      };
    },
  });
}

export interface TenantDashboardStats {
  total_revenue: number;
  today_revenue: number;
  bills_today: number;
  active_workers: number;
  total_workers: number;
  low_stock: number;
  total_customers: number;
  total_products: number;
  total_payments: number;
  outstanding_amount: number;
}

export function useTenantAdminDashboard() {
  return useQuery({
    queryKey: ["tenant-admin", "dashboard"],
    queryFn: async () => {
      const { data } = await api.get("/dashboard/tenant-admin/");
      return data as {
        stats: TenantDashboardStats;
        low_stock_products: Array<{
          id: number;
          name: string;
          stock_quantity: number;
          low_stock_threshold: number;
        }>;
        recent_bills: Array<{
          id: number;
          customer_name: string;
          created_by_name: string;
          status: string;
          total_amount: string;
          paid_amount: string;
          created_at: string;
        }>;
        sales_feed: Array<{
          id: number;
          customer_name: string;
          created_by_name: string;
          status: string;
          total_amount: string;
          paid_amount: string;
          created_at: string;
        }>;
        worker_performance: Array<{
          id: number;
          name: string;
          bills: number;
          revenue: number;
          last_sale: string | null;
        }>;
      };
    },
    refetchInterval: 15000,
  });
}
export function useUsers() {
  return useQuery({
    queryKey: ["users"],
    queryFn: async () => {
      const { data } = await api.get("/users/");
      const list: ApiUser[] = Array.isArray(data) ? data : (data.results ?? data.users ?? []);
      return list;
    },
  });
}

export interface CreateUserPayload {
  username: string;
  password: string;
  first_name: string;
  last_name: string;
  phone_number: string;
  role: "user" | "manager";
  email: string;
}

export function useCreateUser() {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: async (payload: CreateUserPayload) => {
      const { data } = await api.post("/users/create/", payload);
      return data;
    },
    onSuccess: () => qc.invalidateQueries({ queryKey: ["users"] }),
  });
}

export function useUpdateUser() {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: async ({ id, ...patch }: { id: string | number } & Partial<ApiUser>) => {
      const { data } = await api.patch(`/users/${id}/update/`, patch);
      return data;
    },
    onSuccess: () => qc.invalidateQueries({ queryKey: ["users"] }),
  });
}

export function useDeleteUser() {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: async (id: string | number) => {
      await api.delete(`/users/${id}/delete/`);
      return id;
    },
    onSuccess: () => qc.invalidateQueries({ queryKey: ["users"] }),
  });
}

export function useUserPermissions(id: string | number | null) {
  return useQuery({
    queryKey: ["user-permissions", id],
    queryFn: async () => {
      const { data } = await api.get<Record<string, boolean>>(`/users/${id}/permissions/`);
      return data;
    },
    enabled: id != null,
  });
}

export function useUpdateUserPermissions() {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: async ({
      id,
      permissions,
    }: {
      id: string | number;
      permissions: Record<string, boolean>;
    }) => {
      const { data } = await api.patch(`/users/${id}/permissions/update/`, permissions);
      return data;
    },
    onSuccess: (_d, v) => {
      qc.invalidateQueries({ queryKey: ["user-permissions", v.id] });
      qc.invalidateQueries({ queryKey: ["users"] });
    },
  });
}

// ---------- Customers ----------
export interface ApiCustomer {
  id: number;
  name: string;
  phone: string;
  area: string;
  credit_limit: string | number;
  outstanding_balance: string | number;
  available_credit: string | number;
  days_overdue?: number;
  is_active: boolean;
  created_at: string;
  tenant: number;
}

export interface Customer {
  id: string;
  name: string;
  phone: string;
  area: string;
  creditLimit: number;
  outstanding: number;
  availableCredit: number;
  /** Days since the oldest unpaid bill (0 if nothing is owed). */
  daysOverdue: number;
  active: boolean;
  createdAt: string;
}

export interface CustomerLedgerEntry {
  date: string;
  type: "bill" | "payment";
  description: string;
  amount: number;
  balance: number;
}

function parseList<T>(data: unknown): T[] {
  if (Array.isArray(data)) return data as T[];
  if (data && typeof data === "object" && "results" in data) {
    return (data as { results: T[] }).results ?? [];
  }
  return [];
}

/** Fetch every page of a DRF-paginated list (server caps page_size at 100). */
export async function fetchAllPages<T>(
  client: AxiosInstance,
  url: string,
  params: Record<string, unknown> = {},
): Promise<T[]> {
  const first = await client.get(url, { params: { ...params, page_size: 100 } });
  if (Array.isArray(first.data) || !first.data || typeof first.data !== "object") {
    return parseList<T>(first.data);
  }
  const { count = 0, results = [] } = first.data as { count?: number; results?: T[] };
  const pages = Math.ceil(count / 100);
  if (pages <= 1) return results;
  const rest = await Promise.all(
    Array.from({ length: pages - 1 }, (_, i) =>
      client.get(url, { params: { ...params, page_size: 100, page: i + 2 } }),
    ),
  );
  return results.concat(...rest.map((r) => parseList<T>(r.data)));
}

export function mapApiCustomer(c: ApiCustomer): Customer {
  return {
    id: String(c.id),
    name: c.name,
    phone: c.phone,
    area: c.area ?? "",
    creditLimit: Number(c.credit_limit) || 0,
    outstanding: Number(c.outstanding_balance) || 0,
    availableCredit: Number(c.available_credit) || 0,
    daysOverdue: Number(c.days_overdue) || 0,
    active: c.is_active,
    createdAt: c.created_at,
  };
}

const CUSTOMERS_QUERY_KEY = ["api", "customers"] as const;

export function useCustomers() {
  return useQuery({
    queryKey: CUSTOMERS_QUERY_KEY,
    queryFn: async () => {
      return (await fetchAllPages<ApiCustomer>(customersApi, "/")).map(mapApiCustomer);
    },
    refetchOnMount: "always",
  });
}

export interface CreateCustomerPayload {
  name: string;
  phone: string;
  area?: string;
  credit_limit: number;
  is_active?: boolean;
}

export function useCreateCustomer() {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: async (payload: CreateCustomerPayload) => {
      const { data } = await customersApi.post<ApiCustomer>("/", payload);
      return mapApiCustomer(data);
    },
    onSuccess: () => qc.invalidateQueries({ queryKey: CUSTOMERS_QUERY_KEY }),
  });
}

export function useCustomerLedger(customerId: string | null) {
  return useQuery({
    queryKey: ["api", "customers", customerId, "ledger"],
    queryFn: async () => {
      const { data } = await customersApi.get<{
        customer: ApiCustomer;
        ledger: CustomerLedgerEntry[];
      }>(`/${customerId}/ledger/`);
      return {
        customer: mapApiCustomer(data.customer),
        ledger: data.ledger ?? [],
      };
    },
    enabled: customerId != null,
  });
}

export function useRecordCustomerPayment() {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: async ({
      customerId,
      amount,
      notes,
    }: {
      customerId: string;
      amount: number;
      notes?: string;
    }) => {
      const { data } = await customersApi.post(`/${customerId}/payment/`, {
        amount,
        notes: notes ?? "",
      });
      return data;
    },
    onSuccess: (_d, v) => {
      qc.invalidateQueries({ queryKey: CUSTOMERS_QUERY_KEY });
      qc.invalidateQueries({ queryKey: ["api", "customers", String(v.customerId), "ledger"] });
    },
  });
}

// ---------- Products / Inventory ----------
export type ProductUnitType = "single" | "pack" | "carton";

export interface ApiProduct {
  id: number;
  name: string;
  category: string;
  unit_type: ProductUnitType;
  units_per_pack: number;
  packs_per_carton: number;
  buy_price: string | number;
  sell_price: string | number;
  stock_quantity: number;
  low_stock_threshold: number;
  is_active: boolean;
  created_at: string;
  tenant: number;
}

export interface Product {
  id: string;
  name: string;
  category: string;
  unitType: ProductUnitType;
  unitLabel: string;
  unitsPerPack: number;
  piecesPerUnit: number;
  buyPrice: number;
  sellPrice: number;
  stock: number;
  lowThreshold: number;
  active: boolean;
}

export interface StockMovement {
  id: string;
  productId: string;
  productName: string;
  type: string;
  qty: number;
  by: string;
  date: string;
  notes?: string;
}

const UNIT_LABELS: Record<ProductUnitType, string> = {
  single: "Single",
  pack: "Pack",
  carton: "Carton",
};

const PRODUCTS_QUERY_KEY = ["api", "products"] as const;

export function mapApiProduct(p: ApiProduct): Product {
  const unitType = p.unit_type ?? "single";
  return {
    id: String(p.id),
    name: p.name,
    category: p.category ?? "",
    unitType,
    unitLabel: UNIT_LABELS[unitType] ?? unitType,
    unitsPerPack: p.units_per_pack,
    piecesPerUnit: p.packs_per_carton,
    buyPrice: Number(p.buy_price) || 0,
    sellPrice: Number(p.sell_price) || 0,
    stock: p.stock_quantity,
    lowThreshold: p.low_stock_threshold,
    active: p.is_active,
  };
}

const MOVEMENT_LABELS: Record<string, string> = {
  stock_in: "Stock In",
  sale: "Sale",
  adjustment: "Adjustment",
  correction: "Correction",
};

export function useProducts() {
  return useQuery({
    queryKey: PRODUCTS_QUERY_KEY,
    queryFn: async () => {
      return (await fetchAllPages<ApiProduct>(inventoryApi, "/products/")).map(mapApiProduct);
    },
    refetchOnMount: "always",
  });
}

export interface CreateProductPayload {
  name: string;
  category?: string;
  unit_type: ProductUnitType;
  units_per_pack: number;
  packs_per_carton: number;
  buy_price: number;
  sell_price: number;
  low_stock_threshold: number;
  stock_quantity: number;
  is_active?: boolean;
}

export function useCreateProduct() {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: async (payload: CreateProductPayload) => {
      const { data } = await inventoryApi.post<ApiProduct>("/products/", payload);
      return mapApiProduct(data);
    },
    onSuccess: () => qc.invalidateQueries({ queryKey: PRODUCTS_QUERY_KEY }),
  });
}

export type UpdateProductPayload = Partial<CreateProductPayload>;

export function useUpdateProduct() {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: async ({ id, ...payload }: UpdateProductPayload & { id: string }) => {
      const { data } = await inventoryApi.patch<ApiProduct>(`/products/${id}/`, payload);
      return mapApiProduct(data);
    },
    onSuccess: () => qc.invalidateQueries({ queryKey: PRODUCTS_QUERY_KEY }),
  });
}

interface ApiStockMovement {
  id: number;
  product: number;
  product_name: string;
  movement_type: string;
  quantity: number;
  performed_by_name: string;
  notes: string;
  created_at: string;
}

const STOCK_MOVEMENTS_QUERY_KEY = ["api", "stock-movements"] as const;

function mapApiStockMovement(m: ApiStockMovement): StockMovement {
  return {
    id: String(m.id),
    productId: String(m.product),
    productName: m.product_name,
    type: MOVEMENT_LABELS[m.movement_type] ?? m.movement_type,
    qty: m.quantity,
    by: m.performed_by_name,
    date: m.created_at,
    notes: m.notes,
  };
}

export function useStockMovements(productId?: string | null) {
  return useQuery({
    queryKey: [...STOCK_MOVEMENTS_QUERY_KEY, productId ?? "all"],
    queryFn: async () => {
      const params = productId ? { product: productId } : {};
      return (await fetchAllPages<ApiStockMovement>(inventoryApi, "/stock-movements/", params)).map(
        mapApiStockMovement,
      );
    },
    enabled: productId !== null,
  });
}

export interface RecordStockInPayload {
  productId: string;
  quantity: number;
  notes?: string;
}

export function useRecordStockIn() {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: async ({ productId, quantity, notes }: RecordStockInPayload) => {
      const { data } = await inventoryApi.post<{
        product: ApiProduct;
        movement: ApiStockMovement;
      }>(`/products/${productId}/stock-in/`, {
        quantity,
        notes: notes ?? "Stock in",
      });
      return data;
    },
    onSuccess: () => {
      qc.invalidateQueries({ queryKey: PRODUCTS_QUERY_KEY });
      qc.invalidateQueries({ queryKey: STOCK_MOVEMENTS_QUERY_KEY });
    },
  });
}

// ---------- Bills ----------
export interface ApiBillItem {
  id: number;
  product: number;
  product_name: string;
  quantity: number;
  unit_type: string;
  unit_price: string | number;
  total_price: string | number;
}

export interface ApiBill {
  id: number;
  customer: number;
  customer_name: string;
  items: ApiBillItem[];
  total_amount: string | number;
  paid_amount: string | number;
  outstanding_amount: string | number;
  status: string;
  whatsapp_sent: boolean;
  notes: string;
  created_by: number;
  created_by_name: string;
  created_at: string;
}

export interface BillItem {
  productId: string;
  name: string;
  qty: number;
  unit: string;
  price: number;
  total: number;
}

export interface Bill {
  id: string;
  number: string;
  customerId: string;
  customerName: string;
  workerId: string;
  workerName: string;
  items: BillItem[];
  total: number;
  paid: number;
  outstanding: number;
  status: string;
  date: string;
}

const BILLS_QUERY_KEY = ["api", "bills"] as const;

export function mapApiBill(b: ApiBill): Bill {
  return {
    id: String(b.id),
    number: `BILL-${b.id}`,
    customerId: String(b.customer),
    customerName: b.customer_name,
    workerId: String(b.created_by),
    workerName: b.created_by_name,
    items: (b.items ?? []).map((it) => ({
      productId: String(it.product),
      name: it.product_name,
      qty: it.quantity,
      unit: it.unit_type,
      price: Number(it.unit_price) || 0,
      total: Number(it.total_price) || 0,
    })),
    total: Number(b.total_amount) || 0,
    paid: Number(b.paid_amount) || 0,
    outstanding: Number(b.outstanding_amount) || 0,
    status: b.status,
    date: b.created_at,
  };
}

export interface CreateBillItemPayload {
  product: number;
  quantity: number;
  unit_type: "single" | "pack" | "carton";
  unit_price?: number;
}

export interface CreateBillPayload {
  customer: number;
  items: CreateBillItemPayload[];
  notes?: string;
}

export function useBills() {
  return useQuery({
    queryKey: BILLS_QUERY_KEY,
    queryFn: async () => {
      return (await fetchAllPages<ApiBill>(billingApi, "/bills/")).map(mapApiBill);
    },
    refetchOnMount: "always",
  });
}

export function useCreateBill() {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: async (payload: CreateBillPayload) => {
      const { data } = await billingApi.post<ApiBill>("/bills/", payload);
      return mapApiBill(data);
    },
    onSuccess: () => {
      qc.invalidateQueries({ queryKey: BILLS_QUERY_KEY });
      qc.invalidateQueries({ queryKey: CUSTOMERS_QUERY_KEY });
      qc.invalidateQueries({ queryKey: PRODUCTS_QUERY_KEY });
    },
  });
}

export function useRequestBillCorrection() {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: async ({ billId, notes }: { billId: string; notes: string }) => {
      const { data } = await billingApi.post(`/bills/${billId}/correction-request/`, {
        notes,
        correction_data: {},
      });
      return data;
    },
    onSuccess: () => qc.invalidateQueries({ queryKey: BILLS_QUERY_KEY }),
  });
}

// ---------- Reports ----------
export type ReportPeriod = "day" | "week" | "month";

export function useSalesSummary(period: ReportPeriod) {
  return useQuery({
    queryKey: ["reports", "sales-summary", period],
    queryFn: async () => {
      const { data } = await reportsApi.get<{
        data: Array<{ date: string; total_sales: string; bill_count: number }>;
      }>("/sales_summary/", { params: { period } });
      return data.data.map((d) => ({
        date: d.date,
        revenue: Number(d.total_sales) || 0,
        bills: d.bill_count,
      }));
    },
  });
}

export function useWorkerReport(period: ReportPeriod) {
  return useQuery({
    queryKey: ["reports", "workers", period],
    queryFn: async () => {
      const { data } = await reportsApi.get<{
        workers: Array<{
          created_by: number;
          created_by__username: string;
          created_by__first_name: string;
          total_sales: string;
          bill_count: number;
        }>;
      }>("/workers/", { params: { period } });
      return data.workers.map((w) => ({
        id: String(w.created_by),
        name: w.created_by__first_name || w.created_by__username,
        revenue: Number(w.total_sales) || 0,
        bills: w.bill_count,
      }));
    },
  });
}

export function useTopProducts(period: ReportPeriod) {
  return useQuery({
    queryKey: ["reports", "top-products", period],
    queryFn: async () => {
      const { data } = await reportsApi.get<{
        products: Array<{ product_id: number; product__name: string; units: number; revenue: string }>;
      }>("/top-products/", { params: { period } });
      return data.products.map((p) => ({
        id: String(p.product_id),
        name: p.product__name,
        units: p.units,
        revenue: Number(p.revenue) || 0,
      }));
    },
  });
}

/** Total outstanding credit across the whole tenant (not just loaded pages). */
export function useOutstandingTotal() {
  return useQuery({
    queryKey: ["reports", "dashboard"],
    queryFn: async () => {
      const { data } = await reportsApi.get<{ billing: { outstanding_amount: string | number } }>("/dashboard/");
      return Number(data.billing.outstanding_amount) || 0;
    },
  });
}

/** Customers who owe the most, computed server-side (cheap even for thousands of customers). */
export function useTopDebtors(limit = 20) {
  return useQuery({
    queryKey: [...CUSTOMERS_QUERY_KEY, "top-debtors", limit],
    queryFn: async () => {
      const { data } = await customersApi.get<{ results: ApiCustomer[] }>("/", {
        params: { ordering: "-outstanding_balance", page_size: limit },
      });
      return data.results.map(mapApiCustomer).filter((c) => c.outstanding > 0);
    },
  });
}

export function useApproveBillCorrection() {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: async ({ billId, approved }: { billId: string; approved: boolean }) => {
      const { data } = await billingApi.patch(`/bills/${billId}/approve-correction/`, { approved });
      return data;
    },
    onSuccess: () => qc.invalidateQueries({ queryKey: BILLS_QUERY_KEY }),
  });
}
