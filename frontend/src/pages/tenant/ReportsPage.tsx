import { Card } from "@/components/ui-tajir/Card";
import { Badge } from "@/components/ui-tajir/Badge";
import { useBills, useProducts, useWorkers } from "@/mocks/business";
import { useCustomers } from "@/api/services";
import { LineChart, Line, BarChart, Bar, XAxis, YAxis, Tooltip, ResponsiveContainer, CartesianGrid } from "recharts";
import { formatPKR } from "@/lib/format";
import { useState } from "react";
import { cn } from "@/lib/utils";

const presets = ["Today", "This Week", "This Month", "Custom"] as const;

export function ReportsPage() {
  const [preset, setPreset] = useState<typeof presets[number]>("This Week");
  const { data: bills } = useBills();
  const { data: workers } = useWorkers();
  const { data: products } = useProducts();
  const { data: customers } = useCustomers();

  const totalRevenue = (bills ?? []).reduce((s, b) => s + b.total, 0);
  const totalBills = (bills ?? []).length;
  const avgBill = totalBills ? totalRevenue / totalBills : 0;

  const revData = Array.from({ length: 7 }).map((_, i) => ({
    day: ["Mon","Tue","Wed","Thu","Fri","Sat","Sun"][i],
    revenue: 8000 + Math.round(Math.random() * 24000),
  }));
  const workerData = (workers ?? []).map(w => ({ name: `${w.firstName}`, revenue: w.todayRevenue }));

  const productSales = (products ?? []).slice(0, 6).map((p, i) => ({
    rank: i + 1, name: p.name, units: 80 - i * 12, revenue: p.sellPrice * (80 - i * 12),
  }));
  const productTotal = productSales.reduce((s, p) => s + p.revenue, 0);

  const totalOutstanding = (customers ?? []).reduce((s, c) => s + c.outstanding, 0);

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap gap-2">
        {presets.map(p => (
          <button key={p} onClick={() => setPreset(p)} className={cn(
            "px-3 py-1.5 rounded-full text-sm font-medium border transition",
            preset === p ? "bg-brand text-brand-foreground border-brand" : "bg-surface border-border text-muted-foreground hover:bg-muted",
          )}>{p}</button>
        ))}
      </div>

      <Card>
        <h2 className="text-lg font-semibold mb-4">Revenue Overview</h2>
        <div className="h-64">
          <ResponsiveContainer>
            <LineChart data={revData}>
              <CartesianGrid stroke="#e5e7eb" strokeDasharray="3 3" />
              <XAxis dataKey="day" />
              <YAxis />
              <Tooltip formatter={(v: number) => formatPKR(v)} />
              <Line type="monotone" dataKey="revenue" stroke="#0F6E56" strokeWidth={2.5} dot={{ r: 4 }} />
            </LineChart>
          </ResponsiveContainer>
        </div>
        <div className="grid grid-cols-3 gap-3 mt-4">
          <div className="p-3 rounded-lg border border-border"><div className="text-xs text-muted-foreground">Total Revenue</div><div className="text-lg font-bold text-brand">{formatPKR(totalRevenue)}</div></div>
          <div className="p-3 rounded-lg border border-border"><div className="text-xs text-muted-foreground">Total Bills</div><div className="text-lg font-bold">{totalBills}</div></div>
          <div className="p-3 rounded-lg border border-border"><div className="text-xs text-muted-foreground">Avg Bill Size</div><div className="text-lg font-bold">{formatPKR(Math.round(avgBill))}</div></div>
        </div>
      </Card>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <Card>
          <h2 className="text-lg font-semibold mb-3">Worker Performance</h2>
          <div className="h-56">
            <ResponsiveContainer>
              <BarChart data={workerData}>
                <CartesianGrid stroke="#e5e7eb" strokeDasharray="3 3" />
                <XAxis dataKey="name" />
                <YAxis />
                <Tooltip formatter={(v: number) => formatPKR(v)} />
                <Bar dataKey="revenue" fill="#0F6E56" radius={[4,4,0,0]} />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </Card>

        <Card>
          <h2 className="text-lg font-semibold mb-3">Worker Table</h2>
          <table className="w-full text-sm">
            <thead className="text-xs uppercase text-muted-foreground"><tr><th className="text-left py-2">Worker</th><th>Bills</th><th>Revenue</th><th>%</th></tr></thead>
            <tbody>
              {(workers ?? []).map(w => {
                const tot = workerData.reduce((s,d)=>s+d.revenue,0) || 1;
                return (
                  <tr key={w.id} className="border-t border-border">
                    <td className="py-2">{w.firstName} {w.lastName}</td>
                    <td className="text-center">{w.todayBills}</td>
                    <td className="font-semibold text-brand">{formatPKR(w.todayRevenue)}</td>
                    <td className="text-center">{Math.round((w.todayRevenue / tot) * 100)}%</td>
                  </tr>
                );
              })}
            </tbody>
          </table>
        </Card>
      </div>

      <Card>
        <h2 className="text-lg font-semibold mb-3">Top Products</h2>
        <table className="w-full text-sm">
          <thead className="text-xs uppercase text-muted-foreground"><tr><th className="text-left py-2 px-2">Rank</th><th className="text-left py-2">Product</th><th className="text-right py-2">Units</th><th className="text-right py-2">Revenue</th><th className="text-right py-2 px-2">%</th></tr></thead>
          <tbody>
            {productSales.map((p) => (
              <tr key={p.rank} className={cn("border-t border-border", p.rank <= 3 && "bg-brand-soft/30")}>
                <td className={cn("py-2 px-2 font-bold", p.rank <= 3 && "border-l-4 border-brand")}>{p.rank}</td>
                <td className="py-2">{p.name}</td>
                <td className="py-2 text-right">{p.units}</td>
                <td className="py-2 text-right font-semibold">{formatPKR(p.revenue)}</td>
                <td className="py-2 text-right px-2">{Math.round((p.revenue / productTotal) * 100)}%</td>
              </tr>
            ))}
          </tbody>
        </table>
      </Card>

      <Card>
        <div className="flex items-center justify-between mb-3">
          <h2 className="text-lg font-semibold">Outstanding Credit Summary</h2>
          <span className="text-2xl font-bold text-danger">{formatPKR(totalOutstanding)}</span>
        </div>
        <table className="w-full text-sm">
          <thead className="text-xs uppercase text-muted-foreground"><tr><th className="text-left py-2">Customer</th><th className="text-right py-2">Balance</th><th className="text-right py-2">Days Since</th><th className="text-right py-2">Risk</th></tr></thead>
          <tbody>
            {(customers ?? []).filter(c => c.outstanding > 0).map(c => {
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
