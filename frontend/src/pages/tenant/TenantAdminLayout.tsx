import { AppLayout, type SidebarItem } from "@/components/layout/AppLayout";
import { Outlet, useLocation } from "react-router-dom";
import {
  BarChart2,
  LayoutDashboard,
  Package,
  PackagePlus,
  Receipt,
  Settings,
  UserCheck,
  Users,
} from "lucide-react";
import { useMemo } from "react";
import { auth } from "@/lib/auth";

const items: SidebarItem[] = [
  { label: "Dashboard", icon: LayoutDashboard, path: "/dashboard", end: true },
  { label: "Workers", icon: Users, path: "/dashboard/workers" },
  { label: "Products", icon: Package, path: "/dashboard/products" },
  { label: "Customers", icon: UserCheck, path: "/dashboard/customers" },
  { label: "Stock In", icon: PackagePlus, path: "/dashboard/stock-in" },
  { label: "Reports", icon: BarChart2, path: "/dashboard/reports" },
  { label: "Bills", icon: Receipt, path: "/dashboard/bills" },
  { label: "Settings", icon: Settings, path: "/dashboard/settings" },
];

const titles: Record<string, string> = {
  "/dashboard": "Dashboard",
  "/dashboard/workers": "Workers",
  "/dashboard/products": "Products",
  "/dashboard/customers": "Customers",
  "/dashboard/stock-in": "Stock In",
  "/dashboard/reports": "Reports",
  "/dashboard/bills": "Bills",
  "/dashboard/settings": "Settings",
};

export function TenantAdminLayout() {
  const { pathname } = useLocation();
  const title = useMemo(() => {
    if (titles[pathname]) return titles[pathname];
    const m = Object.keys(titles)
      .filter((p) => pathname.startsWith(p) && p !== "/dashboard")
      .sort((a, b) => b.length - a.length)[0];
    return m ? titles[m] : "Dashboard";
  }, [pathname]);
  const profile = auth.profile;
  const userName =
    `${profile?.firstName ?? ""} ${profile?.lastName ?? ""}`.trim() ||
    profile?.username ||
    profile?.email ||
    "Owner";
  return (
    <AppLayout
      brand={{ title: "Tajir Wholesale", subtitle: "by Tajir" }}
      sidebarItems={items}
      topBarTitle={title}
      userName={userName}
      userRole="Owner"
    >
      <Outlet />
    </AppLayout>
  );
}
