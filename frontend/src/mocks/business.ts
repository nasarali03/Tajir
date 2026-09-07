import { useQuery } from "@tanstack/react-query";

export type Worker = {
  id: string;
  firstName: string;
  lastName: string;
  username: string;
  phone: string;
  role: "worker" | "manager";
  active: boolean;
  todayRevenue: number;
  todayBills: number;
  permissions: Record<string, boolean>;
};

export type Product = {
  id: string;
  name: string;
  category: string;
  unitLabel: string;
  unitsPerPack: number;
  piecesPerUnit: number;
  buyPrice: number;
  sellPrice: number;
  stock: number;
  lowThreshold: number;
  active: boolean;
};

export type Customer = {
  id: string;
  name: string;
  phone: string;
  area: string;
  creditLimit: number;
  outstanding: number;
  lastPurchase: string;
  daysOverdue: number;
  active: boolean;
};

export type BillItem = { productId: string; name: string; qty: number; unit: string; price: number };
export type Bill = {
  id: string;
  number: string;
  customerId: string;
  customerName: string;
  workerId: string;
  workerName: string;
  items: BillItem[];
  total: number;
  paid: number;
  status: "confirmed" | "pending" | "cancelled";
  date: string;
};

export type SaleFeed = {
  id: string;
  workerName: string;
  customerName: string;
  amount: number;
  minutesAgo: number;
};

export type StockMovement = {
  id: string;
  productId: string;
  productName: string;
  type: "Stock In" | "Sale" | "Adjustment";
  qty: number;
  cost?: number;
  supplier?: string;
  by: string;
  date: string;
};

const WORKERS: Worker[] = [
  {
    id: "w1", firstName: "Ali", lastName: "Raza", username: "ali",
    phone: "+92 300 1234567", role: "worker", active: true,
    todayRevenue: 18400, todayBills: 7,
    permissions: { create_bills: true, view_all_bills: false, request_corrections: true, view_stock: false, record_stock_in: false, manage_customers: false, view_balances: false, view_reports: false },
  },
  {
    id: "w2", firstName: "Bilal", lastName: "Ahmed", username: "bilal",
    phone: "+92 301 2345678", role: "manager", active: true,
    todayRevenue: 32100, todayBills: 12,
    permissions: { create_bills: true, view_all_bills: true, request_corrections: true, view_stock: true, record_stock_in: true, manage_customers: true, view_balances: true, view_reports: true },
  },
  {
    id: "w3", firstName: "Hamza", lastName: "Khan", username: "hamza",
    phone: "+92 302 3456789", role: "worker", active: true,
    todayRevenue: 9600, todayBills: 4,
    permissions: { create_bills: true, view_all_bills: false, request_corrections: true, view_stock: false, record_stock_in: false, manage_customers: false, view_balances: false, view_reports: false },
  },
  {
    id: "w4", firstName: "Usman", lastName: "Tariq", username: "usman",
    phone: "+92 303 4567890", role: "worker", active: false,
    todayRevenue: 0, todayBills: 0,
    permissions: { create_bills: true, view_all_bills: false, request_corrections: true, view_stock: false, record_stock_in: false, manage_customers: false, view_balances: false, view_reports: false },
  },
];

const PRODUCTS: Product[] = [
  { id: "p1", name: "Bubble Gum Cola", category: "Confectionery", unitLabel: "Carton", unitsPerPack: 12, piecesPerUnit: 24, buyPrice: 900, sellPrice: 1200, stock: 48, lowThreshold: 10, active: true },
  { id: "p2", name: "Glucose Biscuit 100g", category: "Biscuits", unitLabel: "Carton", unitsPerPack: 24, piecesPerUnit: 12, buyPrice: 1800, sellPrice: 2200, stock: 6, lowThreshold: 10, active: true },
  { id: "p3", name: "Tang Orange 250g", category: "Beverages", unitLabel: "Carton", unitsPerPack: 12, piecesPerUnit: 6, buyPrice: 2100, sellPrice: 2700, stock: 0, lowThreshold: 8, active: true },
  { id: "p4", name: "Milk Pak 1L", category: "Dairy", unitLabel: "Carton", unitsPerPack: 12, piecesPerUnit: 1, buyPrice: 2400, sellPrice: 2880, stock: 32, lowThreshold: 12, active: true },
  { id: "p5", name: "Coca Cola 1.5L", category: "Beverages", unitLabel: "Carton", unitsPerPack: 6, piecesPerUnit: 1, buyPrice: 1100, sellPrice: 1380, stock: 4, lowThreshold: 10, active: true },
  { id: "p6", name: "Lays Salted 50g", category: "Snacks", unitLabel: "Box", unitsPerPack: 30, piecesPerUnit: 1, buyPrice: 1200, sellPrice: 1500, stock: 22, lowThreshold: 8, active: true },
];

const CUSTOMERS: Customer[] = [
  { id: "c1", name: "Ahmed Khan", phone: "+92 321 1112233", area: "Saddar", creditLimit: 50000, outstanding: 12400, lastPurchase: "2026-05-11", daysOverdue: 14, active: true },
  { id: "c2", name: "Faisal Traders", phone: "+92 321 2223344", area: "Liaquatabad", creditLimit: 100000, outstanding: 38200, lastPurchase: "2026-04-02", daysOverdue: 40, active: true },
  { id: "c3", name: "Noor Store", phone: "+92 321 3334455", area: "Gulshan", creditLimit: 30000, outstanding: 0, lastPurchase: "2026-05-12", daysOverdue: 0, active: true },
  { id: "c4", name: "City Mart", phone: "+92 321 4445566", area: "Nazimabad", creditLimit: 80000, outstanding: 21800, lastPurchase: "2026-04-22", daysOverdue: 20, active: true },
  { id: "c5", name: "Sajid Kiryana", phone: "+92 321 5556677", area: "Korangi", creditLimit: 20000, outstanding: 5600, lastPurchase: "2026-05-10", daysOverdue: 2, active: true },
];

const BILLS: Bill[] = Array.from({ length: 14 }).map((_, i) => {
  const c = CUSTOMERS[i % CUSTOMERS.length];
  const w = WORKERS[i % WORKERS.length];
  const p = PRODUCTS[i % PRODUCTS.length];
  const qty = (i % 4) + 1;
  const total = p.sellPrice * qty;
  const paid = i % 3 === 0 ? total : Math.floor(total / 2);
  return {
    id: `b${i + 1}`,
    number: `INV-${(2400 + i).toString()}`,
    customerId: c.id,
    customerName: c.name,
    workerId: w.id,
    workerName: `${w.firstName} ${w.lastName}`,
    items: [{ productId: p.id, name: p.name, qty, unit: p.unitLabel, price: p.sellPrice }],
    total,
    paid,
    status: i === 2 ? "pending" : i === 9 ? "cancelled" : "confirmed",
    date: new Date(Date.now() - i * 1000 * 60 * 60 * 6).toISOString(),
  };
});

const FEED: SaleFeed[] = [
  { id: "f1", workerName: "Ali Raza", customerName: "Ahmed Khan", amount: 4800, minutesAgo: 2 },
  { id: "f2", workerName: "Bilal Ahmed", customerName: "Noor Store", amount: 6300, minutesAgo: 7 },
  { id: "f3", workerName: "Hamza Khan", customerName: "City Mart", amount: 2400, minutesAgo: 14 },
  { id: "f4", workerName: "Ali Raza", customerName: "Sajid Kiryana", amount: 1500, minutesAgo: 22 },
  { id: "f5", workerName: "Bilal Ahmed", customerName: "Faisal Traders", amount: 9200, minutesAgo: 31 },
  { id: "f6", workerName: "Ali Raza", customerName: "Ahmed Khan", amount: 3600, minutesAgo: 48 },
];

const MOVEMENTS: StockMovement[] = Array.from({ length: 10 }).map((_, i) => {
  const p = PRODUCTS[i % PRODUCTS.length];
  return {
    id: `m${i + 1}`,
    productId: p.id,
    productName: p.name,
    type: i % 3 === 0 ? "Stock In" : i % 3 === 1 ? "Sale" : "Adjustment",
    qty: (i + 1) * 5,
    cost: i % 3 === 0 ? p.buyPrice : undefined,
    supplier: i % 3 === 0 ? "Karachi Distributors" : undefined,
    by: i % 2 === 0 ? "Bilal Ahmed" : "Owner",
    date: new Date(Date.now() - i * 1000 * 60 * 60 * 24).toISOString(),
  };
});

const sleep = (ms = 250) => new Promise((r) => setTimeout(r, ms));

// state holders for mutations
let workersState = [...WORKERS];
let productsState = [...PRODUCTS];
let customersState = [...CUSTOMERS];

export function useWorkers() {
  return useQuery({ queryKey: ["mock", "workers"], queryFn: async () => { await sleep(); return workersState; } });
}
export function useProducts() {
  return useQuery({ queryKey: ["mock", "products"], queryFn: async () => { await sleep(); return productsState; } });
}
export function useCustomers() {
  return useQuery({ queryKey: ["mock", "customers"], queryFn: async () => { await sleep(); return customersState; } });
}
export function useBills() {
  return useQuery({ queryKey: ["mock", "bills"], queryFn: async () => { await sleep(); return BILLS; } });
}
export function useSalesFeed() {
  return useQuery({
    queryKey: ["mock", "sales-feed"],
    queryFn: async () => { await sleep(150); return FEED; },
    refetchInterval: 15000,
  });
}
export function useStockMovements(productId?: string) {
  return useQuery({
    queryKey: ["mock", "movements", productId],
    queryFn: async () => { await sleep(); return productId ? MOVEMENTS.filter((m) => m.productId === productId) : MOVEMENTS; },
  });
}

export function useDashboardStats() {
  return useQuery({
    queryKey: ["dashboard-stats"],
    queryFn: async () => {
      await sleep(150);
      const todayRevenue = workersState.reduce((s, w) => s + w.todayRevenue, 0);
      const todayBills = workersState.reduce((s, w) => s + w.todayBills, 0);
      const active = workersState.filter((w) => w.active).length;
      const lowStock = productsState.filter((p) => p.stock <= p.lowThreshold).length;
      return { todayRevenue, todayBills, activeWorkers: active, totalWorkers: workersState.length, lowStock };
    },
    refetchInterval: 15000,
  });
}

export const mutations = {
  saveWorkerPermissions(id: string, perms: Record<string, boolean>) {
    workersState = workersState.map((w) => (w.id === id ? { ...w, permissions: perms } : w));
  },
  addWorker(w: Omit<Worker, "id" | "todayRevenue" | "todayBills" | "active" | "permissions">) {
    workersState = [
      ...workersState,
      { ...w, id: `w${Date.now()}`, active: true, todayRevenue: 0, todayBills: 0, permissions: { create_bills: true } },
    ];
  },
  addProduct(p: Omit<Product, "id" | "active">) {
    productsState = [...productsState, { ...p, id: `p${Date.now()}`, active: true }];
  },
  addCustomer(c: Omit<Customer, "id" | "outstanding" | "daysOverdue" | "lastPurchase" | "active">) {
    customersState = [
      ...customersState,
      { ...c, id: `c${Date.now()}`, outstanding: 0, daysOverdue: 0, lastPurchase: new Date().toISOString(), active: true },
    ];
  },
};

export const PERMISSION_GROUPS: { group: string; items: { key: string; label: string; desc: string; default: boolean }[] }[] = [
  {
    group: "Billing",
    items: [
      { key: "create_bills", label: "Can create bills", desc: "Allow this worker to start new sales", default: true },
      { key: "view_all_bills", label: "Can view all bills", desc: "See bills created by other workers", default: false },
      { key: "request_corrections", label: "Can request bill corrections", desc: "Send corrections for owner approval", default: true },
    ],
  },
  {
    group: "Stock",
    items: [
      { key: "view_stock", label: "Can view stock levels", desc: "Read-only access to inventory", default: false },
      { key: "record_stock_in", label: "Can record stock-in", desc: "Add new shipments to inventory", default: false },
    ],
  },
  {
    group: "Customers",
    items: [
      { key: "manage_customers", label: "Can manage customers", desc: "Create and edit customer profiles", default: false },
      { key: "view_balances", label: "Can view customer balances", desc: "See outstanding amounts", default: false },
    ],
  },
  {
    group: "Reports",
    items: [
      { key: "view_reports", label: "Can view reports", desc: "Access analytics and revenue reports", default: false },
    ],
  },
];
