import { AppLayout, type SidebarItem } from "@/components/layout/AppLayout";
import { Outlet, useLocation } from "react-router-dom";
import {
  Building2,
  CreditCard,
  FileText,
  LayoutDashboard,
  Plus,
  Settings,
} from "lucide-react";
import { useMemo } from "react";

const items: SidebarItem[] = [
  { label: "Dashboard", icon: LayoutDashboard, path: "/super-admin", end: true },
  { label: "Tenants", icon: Building2, path: "/super-admin/tenants" },
  { label: "Create Tenant", icon: Plus, path: "/super-admin/tenants/create" },
  { label: "Subscriptions", icon: CreditCard, path: "/super-admin/subscriptions" },
  { label: "System Logs", icon: FileText, path: "/super-admin/logs" },
  { label: "Settings", icon: Settings, path: "/super-admin/settings" },
];

const titles: Record<string, string> = {
  "/super-admin": "Dashboard",
  "/super-admin/tenants": "All Tenants",
  "/super-admin/tenants/create": "Create Tenant",
  "/super-admin/subscriptions": "Subscriptions",
  "/super-admin/logs": "System Logs",
  "/super-admin/settings": "Settings",
};

export function SuperAdminLayout() {
  const { pathname } = useLocation();
  const title = useMemo(() => {
    if (titles[pathname]) return titles[pathname];
    const match = Object.keys(titles)
      .filter((p) => pathname.startsWith(p) && p !== "/super-admin")
      .sort((a, b) => b.length - a.length)[0];
    return match ? titles[match] : "Super Admin";
  }, [pathname]);

  return (
    <AppLayout
      brand={{ title: "Tajir", subtitle: "SUPER ADMIN" }}
      sidebarItems={items}
      topBarTitle={title}
      userName="Super Admin"
      userRole="super_admin"
    >
      <Outlet />
    </AppLayout>
  );
}
