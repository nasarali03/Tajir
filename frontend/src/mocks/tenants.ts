export type TenantStatus = "active" | "trial" | "inactive";
export type TenantPlan = "Basic" | "Standard" | "Pro";

export interface Tenant {
  id: string;
  businessName: string;
  ownerName: string;
  ownerEmail: string;
  ownerPhone: string;
  address: string;
  plan: TenantPlan;
  status: TenantStatus;
  createdAt: string; // ISO
  workers: number;
  totalBills: number;
  revenuePkr: number;
  lastActive: string;
  nextBilling: string;
}

const NAMES = [
  ["Ahmed Wholesale Traders", "Ahmed Raza", "ahmed@traders.pk", "03001234567", "Shop #12, Saddar Market, Rawalpindi"],
  ["Bilal Karyana Store", "Bilal Hussain", "bilal@karyana.pk", "03211234511", "Street 5, Liaquatabad, Karachi"],
  ["Crescent Fabrics", "Sana Mirza", "sana@crescent.pk", "03331234512", "Anarkali Bazaar, Lahore"],
  ["Dilkash Sweets Distributors", "Imran Khan", "imran@dilkash.pk", "03451234513", "Faisalabad GT Road"],
  ["Empire Hardware Co.", "Rashid Ali", "rashid@empire.pk", "03001234514", "Hall Road, Lahore"],
  ["Fresh Fruits Supply", "Hina Tariq", "hina@freshfruits.pk", "03211234515", "Sabzi Mandi, Multan"],
  ["Galaxy Electronics", "Zain Akhtar", "zain@galaxy.pk", "03331234516", "Saddar, Peshawar"],
  ["Hilal Garments House", "Maryam Shah", "maryam@hilal.pk", "03451234517", "Tariq Road, Karachi"],
  ["Indus Stationery", "Nadeem Iqbal", "nadeem@indus.pk", "03001234518", "Urdu Bazaar, Lahore"],
  ["Jhelum Auto Parts", "Asif Mehmood", "asif@jhelum.pk", "03211234519", "Plaza Chowk, Jhelum"],
  ["Kashmir Crockery", "Salman Yousaf", "salman@kashmir.pk", "03331234520", "Cantt Bazaar, Sialkot"],
  ["Lahori Spices Hub", "Rabia Noor", "rabia@spices.pk", "03451234521", "Akbari Mandi, Lahore"],
];

const PLANS: TenantPlan[] = ["Basic", "Standard", "Pro"];
const STATUSES: TenantStatus[] = ["active", "active", "active", "trial", "trial", "inactive"];

export const TENANTS: Tenant[] = NAMES.map(([businessName, ownerName, ownerEmail, ownerPhone, address], i) => ({
  id: `t_${1000 + i}`,
  businessName,
  ownerName,
  ownerEmail,
  ownerPhone,
  address,
  plan: PLANS[i % 3],
  status: STATUSES[i % STATUSES.length],
  createdAt: new Date(Date.now() - (i + 1) * 86400000 * 7).toISOString(),
  workers: 2 + (i % 8),
  totalBills: 50 + i * 37,
  revenuePkr: 25000 + i * 18450,
  lastActive: new Date(Date.now() - i * 3600000).toISOString(),
  nextBilling: new Date(Date.now() + (15 - i) * 86400000).toISOString(),
}));

export const PLAN_PRICES: Record<TenantPlan, number> = {
  Basic: 1500,
  Standard: 3000,
  Pro: 6000,
};

export const PLAN_FEATURES: Record<TenantPlan, string[]> = {
  Basic: ["Up to 3 workers", "500 bills/month", "WhatsApp receipts", "Email support"],
  Standard: ["Up to 10 workers", "Unlimited bills", "Inventory tracking", "Priority support"],
  Pro: ["Unlimited workers", "Multi-branch", "Advanced reports", "Dedicated manager"],
};

export interface SystemLog {
  id: string;
  timestamp: string;
  type: "Error" | "Warning" | "Info" | "Auth";
  user: string;
  action: string;
  ip: string;
}

const LOG_TYPES: SystemLog["type"][] = ["Info", "Auth", "Warning", "Error", "Info", "Auth", "Info"];
const ACTIONS = [
  "User signed in",
  "Tenant created",
  "Tenant subscription changed",
  "Failed login attempt",
  "Database backup completed",
  "WhatsApp gateway timeout",
  "Password reset requested",
  "Tenant deactivated",
  "Plan upgraded",
  "API rate limit warning",
];

export const LOGS: SystemLog[] = Array.from({ length: 15 }).map((_, i) => ({
  id: `log_${i}`,
  timestamp: new Date(Date.now() - i * 1800000).toISOString(),
  type: LOG_TYPES[i % LOG_TYPES.length],
  user: i % 3 === 0 ? "super_admin" : NAMES[i % NAMES.length][1] as string,
  action: ACTIONS[i % ACTIONS.length],
  ip: `203.0.${100 + (i % 50)}.${(i * 7) % 250}`,
}));
