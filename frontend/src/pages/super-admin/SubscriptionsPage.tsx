import { Card, CardHeader } from "@/components/ui-tajir/Card";
import { Button } from "@/components/ui-tajir/Button";
import { Badge } from "@/components/ui-tajir/Badge";
import { Table, THead, TH, TBody, TR, TD } from "@/components/ui-tajir/Table";
import { TENANTS, PLAN_PRICES, PLAN_FEATURES, type TenantPlan } from "@/mocks/tenants";
import { formatDate, formatPKR } from "@/lib/format";
import { Check } from "lucide-react";
import { cn } from "@/lib/utils";

const PLANS: TenantPlan[] = ["Basic", "Standard", "Pro"];

function planVariant(p: TenantPlan) {
  return p === "Basic" ? "purple" : p === "Standard" ? "active" : "trial";
}

export function SubscriptionsPage() {
  return (
    <div className="space-y-6">
      <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
        {PLANS.map((plan) => {
          const count = TENANTS.filter((t) => t.plan === plan).length;
          const featured = plan === "Standard";
          return (
            <div
              key={plan}
              className={cn(
                "rounded-xl bg-surface border p-6 shadow-sm flex flex-col",
                featured ? "border-brand ring-2 ring-brand/20" : "border-border",
              )}
            >
              <div className="flex items-center justify-between">
                <h3 className="text-lg font-semibold">{plan}</h3>
                {featured && <Badge variant="active">Most Popular</Badge>}
              </div>
              <div className="mt-3">
                <span className="text-3xl font-bold">PKR {PLAN_PRICES[plan].toLocaleString()}</span>
                <span className="text-sm text-muted-foreground">/mo</span>
              </div>
              <ul className="mt-5 space-y-2 text-sm flex-1">
                {PLAN_FEATURES[plan].map((f) => (
                  <li key={f} className="flex gap-2 items-start">
                    <Check className="size-4 text-brand mt-0.5 shrink-0" />
                    <span>{f}</span>
                  </li>
                ))}
              </ul>
              <div className="mt-5 pt-4 border-t border-border flex items-center justify-between">
                <span className="text-sm text-muted-foreground">Tenants on this plan</span>
                <span className="font-semibold">{count}</span>
              </div>
            </div>
          );
        })}
      </div>

      <Card>
        <CardHeader title="All Subscriptions" subtitle="Tenant subscription overview." />
        <Table>
          <THead>
            <tr>
              <TH>Tenant</TH>
              <TH>Plan</TH>
              <TH>Status</TH>
              <TH>Amount</TH>
              <TH>Next Billing</TH>
              <TH className="text-right">Actions</TH>
            </tr>
          </THead>
          <TBody>
            {TENANTS.map((t) => (
              <TR key={t.id}>
                <TD className="font-medium">{t.businessName}</TD>
                <TD><Badge variant={planVariant(t.plan)}>{t.plan}</Badge></TD>
                <TD><Badge variant={t.status === "active" ? "active" : t.status === "trial" ? "trial" : "inactive"}>{t.status}</Badge></TD>
                <TD>{formatPKR(PLAN_PRICES[t.plan])}</TD>
                <TD className="text-muted-foreground">{formatDate(t.nextBilling)}</TD>
                <TD className="text-right">
                  <div className="inline-flex gap-2">
                    <Button size="sm" variant="ghost">Change Plan</Button>
                    <Button size="sm" variant="ghost" className="text-danger hover:bg-danger-soft">Cancel</Button>
                  </div>
                </TD>
              </TR>
            ))}
          </TBody>
        </Table>
      </Card>
    </div>
  );
}
