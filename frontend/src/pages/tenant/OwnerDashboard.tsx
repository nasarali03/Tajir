import { Card } from "@/components/ui-tajir/Card";
import { StatCard } from "@/components/ui-tajir/StatCard";
import { Avatar } from "@/components/ui-tajir/Avatar";
import { Button } from "@/components/ui-tajir/Button";
import { Skeleton } from "@/components/ui-tajir/Skeleton";
import { formatPKR } from "@/lib/format";
import {
  AlertTriangle,
  CheckCircle2,
  Plus,
  Receipt,
  TrendingUp,
  Users,
  UserPlus,
  PackagePlus,
  Package,
} from "lucide-react";
import { useSalesFeed, useWorkers, useProducts } from "@/mocks/business";
import { useTenantAdminDashboard, useCustomers } from "@/api/services";
import { Link } from "react-router-dom";

function greeting() {
  const h = new Date().getHours();
  if (h < 12) return "Good morning";
  if (h < 17) return "Good afternoon";
  return "Good evening";
}

export function OwnerDashboard() {
  const { data: dashboard, isLoading: statsLoading } = useTenantAdminDashboard();
  const feed = useSalesFeed();
  const workers = useWorkers();
  const customers = useCustomers();
  const products = useProducts();

  const today = new Date().toLocaleDateString("en-GB", {
    weekday: "long",
    day: "numeric",
    month: "long",
    year: "numeric",
  });

  const lowStock = (products.data ?? []).filter((p) => p.stock <= p.lowThreshold);
  const overdue = (customers.data ?? []).filter((c) => c.outstanding > 0).slice(0, 3);
  const totalOutstanding = (customers.data ?? []).reduce((s, c) => s + c.outstanding, 0);

  const workerTotalToday = (workers.data ?? []).reduce((s, w) => s + w.todayRevenue, 0) || 1;

  return (
    <div className="space-y-6">
      {/* Welcome banner */}
      <div className="bg-gradient-to-r from-brand to-brand-hover text-white rounded-xl p-6 flex flex-col md:flex-row md:items-center md:justify-between gap-3 shadow-sm">
        <div>
          <h1 className="text-2xl font-bold">{greeting()}, Ahmed</h1>
          <p className="text-sm text-white/80 mt-1">Here's what's happening in your shop today.</p>
        </div>
        <div className="text-sm text-white/90 md:text-right">{today}</div>
      </div>

      {/* Stat cards */}
      <div className="grid grid-cols-1 sm:grid-cols-2 xl:grid-cols-4 gap-4">
        {statsLoading ? (
          Array.from({ length: 4 }).map((_, i) => <Skeleton key={i} className="h-28" />)
        ) : (
          <>
            <StatCard
              label="Total Revenue"
              value={formatPKR(dashboard?.stats.total_revenue ?? 0)}
              icon={<TrendingUp className="size-5" />}
              tone="teal"
            />
            <StatCard
              label="Bills Today"
              value={(dashboard?.stats.bills_today ?? 0).toString()}
              icon={<Receipt className="size-5" />}
              tone="purple"
            />
            <StatCard
              label="Active Workers"
              value={`${dashboard?.stats.active_workers ?? 0}/${dashboard?.stats.total_workers ?? 0}`}
              icon={<Users className="size-5" />}
              tone="green"
            />
            <StatCard
              label="Low Stock Alerts"
              value={(dashboard?.stats.low_stock ?? 0).toString()}
              icon={<AlertTriangle className="size-5" />}
              tone="amber"
            />
          </>
        )}
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-5 gap-6">
        {/* Left col 60% */}
        <div className="lg:col-span-3 space-y-6">
          <Card>
            <div className="flex items-center justify-between mb-4">
              <div className="flex items-center gap-2">
                <h2 className="text-lg font-semibold">Live Sales Feed</h2>
                <span className="relative flex size-2">
                  <span className="absolute inline-flex h-full w-full animate-ping rounded-full bg-success opacity-75" />
                  <span className="relative inline-flex size-2 rounded-full bg-success" />
                </span>
              </div>
              <span className="text-xs text-muted-foreground">Auto-refreshes every 15s</span>
            </div>
            <div className="-mx-2">
              {(feed.data ?? []).map((f) => (
                <div
                  key={f.id}
                  className="flex items-center gap-3 px-2 py-3 border-b border-border last:border-0 hover:bg-brand-soft/40 rounded-md transition-colors"
                >
                  <Avatar name={f.workerName} size={36} />
                  <div className="flex-1 min-w-0 text-sm">
                    <span className="font-medium">{f.workerName}</span>
                    <span className="text-muted-foreground"> billed </span>
                    <span className="font-medium">{f.customerName}</span>
                    <span className="text-muted-foreground"> — </span>
                    <span className="font-semibold text-brand">{formatPKR(f.amount)}</span>
                  </div>
                  <span className="text-xs text-muted-foreground whitespace-nowrap">
                    {f.minutesAgo} min ago
                  </span>
                </div>
              ))}
            </div>
            <div className="pt-3 text-right">
              <Link
                to="/dashboard/bills"
                className="text-sm font-medium text-brand hover:underline"
              >
                View all bills →
              </Link>
            </div>
          </Card>

          <Card>
            <h2 className="text-lg font-semibold mb-4">Per-Worker Performance Today</h2>
            <table className="w-full text-sm">
              <thead className="text-left text-xs uppercase text-muted-foreground">
                <tr>
                  <th className="py-2">Worker</th>
                  <th className="py-2">Bills</th>
                  <th className="py-2">Revenue</th>
                  <th className="py-2">Last Sale</th>
                </tr>
              </thead>
              <tbody>
                {(workers.data ?? [])
                  .filter((w) => w.active)
                  .map((w) => (
                    <tr key={w.id} className="border-t border-border">
                      <td className="py-3">
                        <div className="flex items-center gap-2">
                          <Avatar name={`${w.firstName} ${w.lastName}`} size={28} />
                          <span className="font-medium">
                            {w.firstName} {w.lastName}
                          </span>
                        </div>
                      </td>
                      <td>{w.todayBills}</td>
                      <td>
                        <div className="font-bold text-brand">{formatPKR(w.todayRevenue)}</div>
                        <div className="h-1.5 mt-1 bg-muted rounded-full overflow-hidden w-32">
                          <div
                            className="h-full bg-brand rounded-full"
                            style={{ width: `${(w.todayRevenue / workerTotalToday) * 100}%` }}
                          />
                        </div>
                      </td>
                      <td className="text-muted-foreground">just now</td>
                    </tr>
                  ))}
              </tbody>
            </table>
          </Card>
        </div>

        {/* Right col 40% */}
        <div className="lg:col-span-2 space-y-6">
          <Card>
            <div className="flex items-center gap-2 mb-3">
              <AlertTriangle className="size-5 text-warning" />
              <h2 className="text-lg font-semibold">Stock Alerts</h2>
            </div>
            {lowStock.length === 0 ? (
              <div className="text-center py-6 text-sm">
                <CheckCircle2 className="size-8 text-success mx-auto mb-2" />
                <p className="text-muted-foreground">All stock levels are healthy</p>
              </div>
            ) : (
              <ul className="space-y-3">
                {lowStock.slice(0, 3).map((p) => (
                  <li
                    key={p.id}
                    className="flex items-center justify-between gap-3 p-3 rounded-lg border border-warning-soft bg-warning-soft/50"
                  >
                    <div className="min-w-0">
                      <div className="font-medium truncate">{p.name}</div>
                      <div className="text-xs text-warning-foreground">
                        Only {p.stock} {p.unitLabel.toLowerCase()}s left
                      </div>
                    </div>
                    <Button
                      size="sm"
                      variant="secondary"
                      className="!border-warning !text-warning-foreground"
                    >
                      Reorder
                    </Button>
                  </li>
                ))}
              </ul>
            )}
          </Card>

          <Card>
            <div className="flex items-center justify-between mb-3">
              <h2 className="text-lg font-semibold">Outstanding Credit</h2>
              <span className="text-lg font-bold text-danger">{formatPKR(totalOutstanding)}</span>
            </div>
            <ul className="space-y-2">
              {overdue.map((c) => (
                <li
                  key={c.id}
                  className="flex items-center justify-between text-sm py-2 border-b border-border last:border-0"
                >
                  <div>
                    <div className="font-medium">{c.name}</div>
                    <div
                      className={`text-xs ${c.daysOverdue > 30 ? "text-danger" : "text-muted-foreground"}`}
                    >
                      {c.daysOverdue} days overdue
                    </div>
                  </div>
                  <span className="font-semibold text-danger">{formatPKR(c.outstanding)}</span>
                </li>
              ))}
            </ul>
            <div className="pt-3 text-right">
              <Link
                to="/dashboard/customers"
                className="text-sm font-medium text-brand hover:underline"
              >
                View all →
              </Link>
            </div>
          </Card>

          <Card>
            <h2 className="text-lg font-semibold mb-3">Quick Actions</h2>
            <div className="space-y-2">
              <Link to="/app/billing">
                <Button fullWidth leftIcon={<Plus className="size-4" />}>
                  New Bill
                </Button>
              </Link>
              <Link to="/dashboard/stock-in">
                <Button fullWidth variant="secondary" leftIcon={<PackagePlus className="size-4" />}>
                  Record Stock In
                </Button>
              </Link>
              <Link to="/dashboard/customers">
                <Button fullWidth variant="ghost" leftIcon={<UserPlus className="size-4" />}>
                  Add Customer
                </Button>
              </Link>
              <Link to="/dashboard/products">
                <Button fullWidth variant="ghost" leftIcon={<Package className="size-4" />}>
                  Add Product
                </Button>
              </Link>
            </div>
          </Card>
        </div>
      </div>
    </div>
  );
}
