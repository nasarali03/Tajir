import { useState, useEffect, useMemo } from "react";
import { Avatar } from "@/components/ui-tajir/Avatar";
import { Button } from "@/components/ui-tajir/Button";
import { Input } from "@/components/ui-tajir/Input";
import {
  useCustomers,
  useProducts,
  useCreateBill,
  type Product,
  type Customer,
  type ProductUnitType,
} from "@/api/services";
import { formatPKR } from "@/lib/format";
import { Check, Minus, Plus, Search, X, CheckCircle2 } from "lucide-react";
import { toast } from "sonner";
import { cn } from "@/lib/utils";

type SaleUnit = "Pack" | "Carton";
type LineItem = { product: Product; unit: SaleUnit; qty: number };

const DRAFT_KEY = "tajir.bill.draft";

function toApiUnit(unit: SaleUnit): ProductUnitType {
  return unit.toLowerCase() as ProductUnitType;
}

function unitPriceForProduct(product: Product, unit: SaleUnit): number {
  if (unit === "Carton") {
    return product.sellPrice * product.piecesPerUnit;
  }
  return product.sellPrice;
}

function lineTotal(item: LineItem): number {
  return unitPriceForProduct(item.product, item.unit) * item.qty;
}

export function BillingScreen() {
  const { data: customers } = useCustomers();
  const { data: products } = useProducts();
  const createBill = useCreateBill();
  const [now, setNow] = useState(new Date());
  const [custSearch, setCustSearch] = useState("");
  const [customer, setCustomer] = useState<Customer | null>(null);
  const [prodSearch, setProdSearch] = useState("");
  const [items, setItems] = useState<LineItem[]>([]);
  const [showSuccess, setShowSuccess] = useState<{ amount: number; name: string } | null>(null);

  useEffect(() => {
    const t = setInterval(() => setNow(new Date()), 1000);
    return () => clearInterval(t);
  }, []);

  useEffect(() => {
    try {
      const raw = localStorage.getItem(DRAFT_KEY);
      if (!raw) return;
      const d = JSON.parse(raw) as { customer?: Customer; items?: LineItem[] };
      if (d.customer) setCustomer(d.customer);
      if (d.items) setItems(d.items);
    } catch {
      /* ignore invalid draft */
    }
  }, []);

  useEffect(() => {
    if (customer || items.length) {
      localStorage.setItem(DRAFT_KEY, JSON.stringify({ customer, items }));
    }
  }, [customer, items]);

  const custResults = useMemo(() => {
    if (!custSearch || customer) return [];
    return (customers ?? [])
      .filter(
        (c) =>
          c.name.toLowerCase().includes(custSearch.toLowerCase()) || c.phone.includes(custSearch),
      )
      .slice(0, 5);
  }, [custSearch, customers, customer]);

  const prodResults = useMemo(() => {
    if (!prodSearch) return [];
    return (products ?? [])
      .filter((p) => p.active && p.name.toLowerCase().includes(prodSearch.toLowerCase()))
      .slice(0, 5);
  }, [prodSearch, products]);

  const total = items.reduce((s, it) => s + lineTotal(it), 0);

  const addProduct = (p: Product) => {
    setItems((prev) => [...prev, { product: p, unit: "Carton", qty: 1 }]);
    setProdSearch("");
  };
  const updateItem = (i: number, patch: Partial<LineItem>) =>
    setItems((p) => p.map((it, idx) => (idx === i ? { ...it, ...patch } : it)));
  const removeItem = (i: number) => setItems((p) => p.filter((_, idx) => idx !== i));

  const confirm = async () => {
    if (!customer || items.length === 0) return;
    try {
      await createBill.mutateAsync({
        customer: Number(customer.id),
        items: items.map((it) => ({
          product: Number(it.product.id),
          quantity: it.qty,
          unit_type: toApiUnit(it.unit),
          unit_price: unitPriceForProduct(it.product, it.unit),
        })),
        notes: "",
      });
      setShowSuccess({ amount: total, name: customer.name });
      localStorage.removeItem(DRAFT_KEY);
      setTimeout(() => {
        setShowSuccess(null);
        setCustomer(null);
        setItems([]);
        setCustSearch("");
        setProdSearch("");
      }, 2000);
    } catch (e: unknown) {
      const err = e as { response?: { data?: Record<string, unknown> } };
      const data = err.response?.data;
      let msg = "Failed to create bill";
      if (typeof data?.detail === "string") msg = data.detail;
      else if (typeof data?.error === "string") msg = data.error;
      else if (data?.items && typeof data.items === "string") msg = data.items;
      toast.error(msg);
    }
  };

  const hasDraft = typeof window !== "undefined" && !!localStorage.getItem(DRAFT_KEY);

  return (
    <div className="space-y-4 pb-32">
      <div className="text-center text-xs text-muted-foreground">{now.toLocaleTimeString()}</div>
      {hasDraft && (customer || items.length > 0) && (
        <div className="bg-warning-soft border border-warning text-warning-foreground text-xs p-2 rounded-lg">
          Draft saved automatically
        </div>
      )}

      {!customer ? (
        <div>
          <h2 className="text-sm font-semibold mb-2">1. Select Customer</h2>
          <Input
            value={custSearch}
            onChange={(e) => setCustSearch(e.target.value)}
            placeholder="Search customer name or phone…"
            leftIcon={<Search className="size-4" />}
            className="!h-[52px] !text-base"
          />
          <div className="mt-2 space-y-2">
            {custResults.map((c) => (
              <button
                key={c.id}
                type="button"
                onClick={() => setCustomer(c)}
                className="w-full flex items-center gap-3 p-3 rounded-lg border border-border bg-surface text-left hover:bg-muted"
              >
                <Avatar name={c.name} size={40} />
                <div className="flex-1 min-w-0">
                  <div className="font-semibold text-sm">{c.name}</div>
                  <div className="text-xs text-muted-foreground">{c.phone}</div>
                </div>
                {c.outstanding > 0 && (
                  <span className="text-xs px-2 py-1 rounded-full bg-danger-soft text-danger font-semibold">
                    {formatPKR(c.outstanding)}
                  </span>
                )}
              </button>
            ))}
          </div>
        </div>
      ) : (
        <div className="flex items-center gap-3 p-3 rounded-lg border border-success bg-brand-soft/40">
          <CheckCircle2 className="size-5 text-success shrink-0" />
          <Avatar name={customer.name} size={36} />
          <div className="flex-1 min-w-0">
            <div className="font-semibold text-sm truncate">{customer.name}</div>
            <div className="text-xs text-muted-foreground">
              Outstanding: {formatPKR(customer.outstanding)}
            </div>
          </div>
          <button
            type="button"
            onClick={() => setCustomer(null)}
            className="text-xs text-brand font-medium"
          >
            Change
          </button>
        </div>
      )}

      {customer && (
        <div>
          <div className="flex items-center justify-between mb-2">
            <h2 className="text-sm font-semibold">2. Add Products</h2>
            {items.length > 0 && (
              <span className="text-xs px-2 py-0.5 rounded-full bg-brand-soft text-brand-soft-foreground font-semibold">
                {items.length} items
              </span>
            )}
          </div>
          <Input
            value={prodSearch}
            onChange={(e) => setProdSearch(e.target.value)}
            placeholder="Search product…"
            leftIcon={<Search className="size-4" />}
            className="!h-[52px] !text-base"
          />
          <div className="mt-2 space-y-2">
            {prodResults.map((p) => (
              <button
                key={p.id}
                type="button"
                onClick={() => addProduct(p)}
                className="w-full flex items-center justify-between p-3 rounded-lg border border-border bg-surface text-left hover:bg-muted"
              >
                <div>
                  <div className="font-semibold text-sm">{p.name}</div>
                  <div className="text-xs text-muted-foreground">
                    {p.unitLabel} · {formatPKR(p.sellPrice)} / pack · stock {p.stock} cartons
                  </div>
                </div>
                <Plus className="size-5 text-brand" />
              </button>
            ))}
          </div>

          <div className="mt-3 space-y-2">
            {items.map((it, i) => (
              <div key={i} className="p-3 rounded-lg border border-border bg-surface space-y-2">
                <div className="flex items-start justify-between gap-2">
                  <div className="font-semibold text-sm truncate flex-1">{it.product.name}</div>
                  <button
                    type="button"
                    onClick={() => removeItem(i)}
                    className="p-1 rounded hover:bg-danger-soft"
                  >
                    <X className="size-4 text-danger" />
                  </button>
                </div>
                <div className="flex gap-1">
                  {(["Pack", "Carton"] as const).map((u) => (
                    <button
                      key={u}
                      type="button"
                      onClick={() => updateItem(i, { unit: u })}
                      className={cn(
                        "flex-1 px-2 py-1.5 rounded-full text-xs font-medium border",
                        it.unit === u
                          ? "bg-brand text-white border-brand"
                          : "bg-surface border-border text-muted-foreground",
                      )}
                    >
                      {u}
                    </button>
                  ))}
                </div>
                <div className="flex items-center gap-2">
                  <button
                    type="button"
                    onClick={() => updateItem(i, { qty: Math.max(1, it.qty - 1) })}
                    className="size-12 rounded-lg border border-border flex items-center justify-center"
                  >
                    <Minus className="size-5" />
                  </button>
                  <input
                    type="number"
                    value={it.qty}
                    onChange={(e) =>
                      updateItem(i, { qty: Math.max(1, Number(e.target.value) || 1) })
                    }
                    className="flex-1 h-12 text-center text-lg font-bold border border-border rounded-lg"
                  />
                  <button
                    type="button"
                    onClick={() => updateItem(i, { qty: it.qty + 1 })}
                    className="size-12 rounded-lg border border-border flex items-center justify-center"
                  >
                    <Plus className="size-5" />
                  </button>
                  <div className="ml-auto font-bold text-brand">
                    {formatPKR(Math.round(lineTotal(it)))}
                  </div>
                </div>
              </div>
            ))}
          </div>
        </div>
      )}

      {customer && items.length > 0 && (
        <div className="fixed bottom-14 inset-x-0 bg-surface border-t border-border shadow-[0_-4px_12px_rgba(0,0,0,0.06)] p-4 z-20">
          <div className="max-w-md mx-auto">
            <div className="flex items-baseline justify-between mb-1">
              <span className="text-sm text-muted-foreground">Total</span>
              <span className="text-2xl font-bold text-brand">{formatPKR(Math.round(total))}</span>
            </div>
            <div className="text-xs text-muted-foreground mb-3">
              {customer.name} owes {formatPKR(Math.round(customer.outstanding + total))} total after
              this
            </div>
            <Button
              fullWidth
              loading={createBill.isPending}
              onClick={confirm}
              className="!h-[52px] !text-base"
            >
              Confirm Bill
            </Button>
          </div>
        </div>
      )}

      {showSuccess && (
        <div className="fixed inset-0 bg-white z-50 flex flex-col items-center justify-center animate-in fade-in">
          <div className="size-24 rounded-full bg-brand-soft flex items-center justify-center mb-4">
            <Check className="size-14 text-success" strokeWidth={3} />
          </div>
          <div className="text-2xl font-bold mb-2">Bill Confirmed!</div>
          <div className="text-3xl font-bold text-brand mb-2">
            {formatPKR(Math.round(showSuccess.amount))}
          </div>
          <div className="text-sm text-muted-foreground">Bill created for {showSuccess.name}</div>
        </div>
      )}
    </div>
  );
}
