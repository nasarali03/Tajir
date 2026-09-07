import { BrowserRouter, Navigate, Route, Routes } from "react-router-dom";
import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import { useEffect, useState } from "react";
import { Toaster } from "sonner";
import { auth } from "@/lib/auth";
import { ProtectedRoute } from "@/components/ProtectedRoute";
import LoginPage from "@/pages/LoginPage";
import ForgotPasswordPage from "@/pages/ForgotPasswordPage";
import ResetPasswordPage from "@/pages/ResetPasswordPage";
import { SuperAdminLayout } from "@/pages/super-admin/SuperAdminLayout";
import { SuperAdminDashboard } from "@/pages/super-admin/SuperAdminDashboard";
import { TenantsListPage } from "@/pages/super-admin/TenantsListPage";
import { CreateTenantPage } from "@/pages/super-admin/CreateTenantPage";
import { SubscriptionsPage } from "@/pages/super-admin/SubscriptionsPage";
import { SystemLogsPage } from "@/pages/super-admin/SystemLogsPage";
import { SettingsPage } from "@/pages/super-admin/SettingsPage";

import { TenantAdminLayout } from "@/pages/tenant/TenantAdminLayout";
import { OwnerDashboard } from "@/pages/tenant/OwnerDashboard";
import { WorkersPage } from "@/pages/tenant/WorkersPage";
import { ProductsPage } from "@/pages/tenant/ProductsPage";
import { CustomersPage } from "@/pages/tenant/CustomersPage";
import { BillsPage } from "@/pages/tenant/BillsPage";
import { StockInPage } from "@/pages/tenant/StockInPage";
import { ReportsPage } from "@/pages/tenant/ReportsPage";
import { TenantSettingsPage } from "@/pages/tenant/TenantSettingsPage";

import { WorkerLayout } from "@/pages/worker/WorkerLayout";
import { BillingScreen } from "@/pages/worker/BillingScreen";
import { MyBillsPage } from "@/pages/worker/MyBillsPage";
import { WorkerStockInPage } from "@/pages/worker/WorkerStockInPage";

function RootRedirect() {
  return <Navigate to={auth.isAuthed() ? auth.homeFor(auth.role) : "/login"} replace />;
}

export function App() {
  const [mounted, setMounted] = useState(false);
  useEffect(() => setMounted(true), []);
  const [client] = useState(() => new QueryClient({
    defaultOptions: { queries: { staleTime: 30_000, refetchOnWindowFocus: false } },
  }));
  if (!mounted) return null;

  return (
    <QueryClientProvider client={client}>
      <BrowserRouter>
        <Toaster position="bottom-right" richColors />
        <Routes>
          <Route path="/" element={<RootRedirect />} />
          <Route path="/login" element={<LoginPage />} />
          <Route path="/forgot-password" element={<ForgotPasswordPage />} />
          <Route path="/reset-password" element={<ResetPasswordPage />} />

          <Route
            path="/super-admin"
            element={<ProtectedRoute allow={["super_admin"]}><SuperAdminLayout /></ProtectedRoute>}
          >
            <Route index element={<SuperAdminDashboard />} />
            <Route path="tenants" element={<TenantsListPage />} />
            <Route path="tenants/create" element={<CreateTenantPage />} />
            <Route path="subscriptions" element={<SubscriptionsPage />} />
            <Route path="logs" element={<SystemLogsPage />} />
            <Route path="settings" element={<SettingsPage />} />
          </Route>

          <Route
            path="/dashboard"
            element={<ProtectedRoute allow={["owner"]}><TenantAdminLayout /></ProtectedRoute>}
          >
            <Route index element={<OwnerDashboard />} />
            <Route path="workers" element={<WorkersPage />} />
            <Route path="products" element={<ProductsPage />} />
            <Route path="customers" element={<CustomersPage />} />
            <Route path="bills" element={<BillsPage />} />
            <Route path="stock-in" element={<StockInPage />} />
            <Route path="reports" element={<ReportsPage />} />
            <Route path="settings" element={<TenantSettingsPage />} />
          </Route>

          <Route
            path="/app"
            element={<ProtectedRoute allow={["worker", "manager"]}><WorkerLayout /></ProtectedRoute>}
          >
            <Route index element={<Navigate to="/app/billing" replace />} />
            <Route path="billing" element={<BillingScreen />} />
            <Route path="bills" element={<MyBillsPage />} />
            <Route path="stock-in" element={<WorkerStockInPage />} />
          </Route>

          <Route path="*" element={<RootRedirect />} />
        </Routes>
      </BrowserRouter>
    </QueryClientProvider>
  );
}
