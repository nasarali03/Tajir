import { Card } from "@/components/ui-tajir/Card";
import { Badge } from "@/components/ui-tajir/Badge";
import { Skeleton } from "@/components/ui-tajir/Skeleton";
import {
  useOutstandingTotal,
  useSalesSummary,
  useTopDebtors,
  useTopProducts,
  useWorkerReport,
  type ReportPeriod,
} from "@/api/services";
import { LineChart, Line, BarChart, Bar, XAxis, YAxis, Tooltip, ResponsiveContainer, CartesianGrid } from "recharts";
import { formatPKR } from "@/lib/format";
import { useState } from "react";
import { cn } from "@/lib/utils";

const presets: { label: string; period: ReportPeriod }[] = [
  { label: "Today", period: "day" },
  { label: "This Week", period: "week" },
  { label: "This Month", period: "month" },
];

function Empty({ children = "No data for this period." }: { children?: string }) {
  return <p className="py-8 text-center text-sm text-muted-foreground">{children}</p>;
}

export function ReportsPage() {
  const [period, setPeriod] = useState<ReportPeriod>("week");
  const sales = useSalesSummary(period);
  const workers = useWorkerReport(period);
  const products = useTopProducts(period);
  const debtors = useTopDebtors(20);
  const outstanding = useOutstandingTotal();

  const days = sales.data ?? [];
  const totalRevenue = days.reduce((s, d) => s + d.revenue, 0);
  const totalBills = days.reduce((s, d) => s + d.bills, 0);
  const avgBill = totalBills ? totalRevenue / totalBills : 0;
  const chartData = days.map((d) => ({
    day: new Date(d.date).toLocaleDateString("en-GB", { day: "numeric", month: "short" }),
    revenue: d.revenue,
  }));

  const workerRows = workers.data ?? [];
  const workerTotal = workerRows.reduce((s, w) => s + w.revenue, 0) || 1;
  const productRows = products.data ?? [];
  const productTotal = productRows.reduce((s, p) => s + p.revenue, 0) || 1;

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap gap-2">
        {presets.map((p) => (
          <button
            key={p.period}
            onClick={() => setPeriod(p.period)}
            className={cn(
              "px-3 py-1.5 rounded-full text-sm font-medium border transition",
              period === p.period
                ? "bg-brand text-brand-foreground border-brand"
                : "bg-surface border-border text-muted-foreground hover:bg-muted",
            )}
          >
            {p.label}
          </button>
        ))}
      </div>

      <Card>
        <h2 className="text-lg font-semibold mb-4">Revenue Overview</h2>
        {sales.isLoading ? (
          <Skeleton className="h-64" />
        ) : chartData.length === 0 ? (
          <Empty />
        ) : (
          <div className="h-64">
            <ResponsiveContainer>
              <LineChart data={chartData}>
                <CartesianGrid stroke="#e5e7eb" strokeDasharray="3 3" />
                <XAxis dataKey="day" />
                <YAxis />
                <Tooltip formatter={(v: number) => formatPKR(v)} />
                <Line type="monotone" dataKey="revenue" stroke="#0F6E56" strokeWidth={2.5} dot={{ r: 4 }} />
              </LineChart>
            </ResponsiveContainer>
          </div>
        )}
        <div className="grid grid-cols-3 gap-3 mt-4">
          <div className="p-3 rounded-lg border border-border"><div className="text-xs text-muted-foreground">Total Revenue</div><div className="text-lg font-bold text-brand">{formatPKR(totalRevenue)}</div></div>
          <div className="p-3 rounded-lg border border-border"><div className="text-xs text-muted-foreground">Total Bills</div><div className="text-lg font-bold">{totalBills}</div></div>
          <div className="p-3 rounded-lg border border-border"><div className="text-xs text-muted-foreground">Avg Bill Size</div><div className="text-lg font-bold">{formatPKR(Math.round(avgBill))}</div></div>
        </div>
      </Card>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <Card>
          <h2 className="text-lg font-semibold mb-3">Worker Performance</h2>
          {workerRows.length === 0 ? (
            <Empty />
          ) : (
            <div className="h-56">
              <ResponsiveContainer>
                <BarChart data={workerRows}>
                  <CartesianGrid stroke="#e5e7eb" strokeDasharray="3 3" />
                  <XAxis dataKey="name" />
                  <YAxis />
                  <Tooltip formatter={(v: number) => formatPKR(v)} />
                  <Bar dataKey="revenue" fill="#0F6E56" radius={[4, 4, 0, 0]} />
                </BarChart>
              </ResponsiveContainer>
            </div>
          )}
        </Card>

        <Card>
          <h2 className="text-lg font-semibold mb-3">Worker Table</h2>
          <table className="w-full text-sm">
            <thead className="text-xs uppercase text-muted-foreground"><tr><th className="text-left py-2">Worker</th><th>Bills</th><th>Revenue</th><th>%</th></tr></thead>
            <tbody>
              {workerRows.map((w) => (
                <tr key={w.id} className="border-t border-border">
                  <td className="py-2">{w.name}</td>
                  <td className="text-center">{w.bills}</td>
                  <td className="font-semibold text-brand">{formatPKR(w.revenue)}</td>
                  <td className="text-center">{Math.round((w.revenue / workerTotal) * 100)}%</td>
                </tr>
              ))}
            </tbody>
          </table>
        </Card>
      </div>

      <Card>
        <h2 className="text-lg font-semibold mb-3">Top Products</h2>
        {productRows.length === 0 ? (
          <Empty />
        ) : (
          <table className="w-full text-sm">
            <thead className="text-xs uppercase text-muted-foreground"><tr><th className="text-left py-2 px-2">Rank</th><th className="text-left py-2">Product</th><th className="text-right py-2">Units</th><th className="text-right py-2">Revenue</th><th className="text-right py-2 px-2">%</th></tr></thead>
            <tbody>
              {productRows.map((p, i) => (
                <tr key={p.id} className={cn("border-t border-border", i < 3 && "bg-brand-soft/30")}>
                  <td className={cn("py-2 px-2 font-bold", i < 3 && "border-l-4 border-brand")}>{i + 1}</td>
                  <td className="py-2">{p.name}</td>
                  <td className="py-2 text-right">{p.units}</td>
                  <td className="py-2 text-right font-semibold">{formatPKR(p.revenue)}</td>
                  <td className="py-2 text-right px-2">{Math.round((p.revenue / productTotal) * 100)}%</td>
                </tr>
              ))}
            </tbody>
          </table>
        )}
      </Card>

      <Card>
        <div className="flex items-center justify-between mb-3">
          <h2 className="text-lg font-semibold">Outstanding Credit Summary</h2>
          <span className="text-2xl font-bold text-danger">{formatPKR(outstanding.data ?? 0)}</span>
        </div>
        <p className="text-xs text-muted-foreground mb-2">Top 20 customers by balance</p>
        <table className="w-full text-sm">
          <thead className="text-xs uppercase text-muted-foreground"><tr><th className="text-left py-2">Customer</th><th className="text-right py-2">Balance</th><th className="text-right py-2">Days Since</th><th className="text-right py-2">Risk</th></tr></thead>
          <tbody>
            {(debtors.data ?? []).map((c) => {
              const risk = c.daysOverdue > 30 ? "High" : c.daysOverdue > 14 ? "Medium" : "Low";
              const v = risk === "High" ? "danger" : risk === "Medium" ? "warning" : "active";
              return (
                <tr key={c.id} className="border-t border-border">
                  <td className="py-2">{c.name}</td>
                  <td className="py-2 text-right font-semibold text-danger">{formatPKR(c.outstanding)}</td>
                  <td className="py-2 text-right">{c.daysOverdue}</td>
                  <td className="py-2 text-right"><Badge variant={v as never}>{risk}</Badge></td>
                </tr>
              );
            })}
          </tbody>
        </table>
      </Card>
    </div>
  );
}
