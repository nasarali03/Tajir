import { Card } from "@/components/ui-tajir/Card";
import { Button } from "@/components/ui-tajir/Button";
import { Input } from "@/components/ui-tajir/Input";
import { useProducts, useStockMovements, useRecordStockIn } from "@/api/services";
import { useState } from "react";
import { Check, Minus, Plus } from "lucide-react";
import { toast } from "sonner";
import { formatDate } from "@/lib/format";

export function WorkerStockInPage() {
  const { data: products } = useProducts();
  const { data: movements } = useStockMovements();
  const recordStockIn = useRecordStockIn();
  const [productId, setProductId] = useState("");
  const [qty, setQty] = useState(1);
  const [supplier, setSupplier] = useState("");
  const [notes, setNotes] = useState("");
  const [done, setDone] = useState(false);

  const stockInMovements = (movements ?? []).filter((m) => m.type === "Stock In").slice(0, 5);

  if (done) {
    return (
      <div className="flex flex-col items-center justify-center text-center py-16">
        <div className="size-20 rounded-full bg-brand-soft flex items-center justify-center mb-4">
          <Check className="size-12 text-success" strokeWidth={3} />
        </div>
        <h2 className="text-xl font-bold">Stock recorded!</h2>
        <Button
          className="mt-6"
          onClick={() => {
            setDone(false);
            setProductId("");
            setQty(1);
            setSupplier("");
            setNotes("");
          }}
        >
          Record Another
        </Button>
      </div>
    );
  }

  const onSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!productId || qty < 1 || !supplier.trim()) {
      toast.error("Please fill all required fields");
      return;
    }
    const noteParts = [`Supplier: ${supplier.trim()}`];
    if (notes.trim()) noteParts.push(notes.trim());

    try {
      await recordStockIn.mutateAsync({
        productId,
        quantity: qty,
        notes: noteParts.join(". "),
      });
      setDone(true);
    } catch (e: unknown) {
      const err = e as { response?: { data?: { error?: string; detail?: string } } };
      const msg =
        err.response?.data?.error ?? err.response?.data?.detail ?? "Could not record stock";
      toast.error(typeof msg === "string" ? msg : "Could not record stock");
    }
  };

  return (
    <div className="space-y-4">
      <Card className="!p-4">
        <form onSubmit={onSubmit} className="space-y-3">
          <div>
            <label className="block text-sm font-medium mb-1.5">Product</label>
            <select
              value={productId}
              onChange={(e) => setProductId(e.target.value)}
              className="h-[52px] w-full rounded-lg border border-input bg-surface px-3 text-base"
            >
              <option value="">Select product…</option>
              {(products ?? []).map((p) => (
                <option key={p.id} value={p.id}>
                  {p.name} (stock: {p.stock})
                </option>
              ))}
            </select>
          </div>
          <div>
            <label className="block text-sm font-medium mb-1.5">Quantity</label>
            <div className="flex items-center gap-2">
              <button
                type="button"
                onClick={() => setQty(Math.max(1, qty - 1))}
                className="size-12 rounded-lg border border-border flex items-center justify-center"
              >
                <Minus />
              </button>
              <input
                type="number"
                value={qty}
                onChange={(e) => setQty(Math.max(1, Number(e.target.value) || 1))}
                className="flex-1 h-12 text-center text-lg font-bold border border-border rounded-lg"
              />
              <button
                type="button"
                onClick={() => setQty(qty + 1)}
                className="size-12 rounded-lg border border-border flex items-center justify-center"
              >
                <Plus />
              </button>
            </div>
          </div>
          <Input label="Supplier" value={supplier} onChange={(e) => setSupplier(e.target.value)} />
          <div>
            <label className="block text-sm font-medium mb-1.5">Notes (optional)</label>
            <textarea
              value={notes}
              onChange={(e) => setNotes(e.target.value)}
              className="w-full rounded-lg border border-input p-2 text-sm"
              rows={3}
            />
          </div>
          <Button
            type="submit"
            fullWidth
            loading={recordStockIn.isPending}
            className="!h-[52px] !text-base !bg-success"
          >
            Record Stock In
          </Button>
        </form>
      </Card>

      <div>
        <h3 className="text-sm font-semibold mb-2">Recent Stock In</h3>
        <ul className="space-y-2">
          {stockInMovements.map((m) => (
            <li
              key={m.id}
              className="flex justify-between p-3 rounded-lg border border-border bg-surface text-sm"
            >
              <div>
                <div className="font-medium">{m.productName}</div>
                <div className="text-xs text-muted-foreground">Qty {m.qty}</div>
              </div>
              <div className="text-xs text-muted-foreground">{formatDate(m.date)}</div>
            </li>
          ))}
          {stockInMovements.length === 0 && (
            <li className="text-sm text-muted-foreground text-center py-4">
              No stock-in entries yet.
            </li>
          )}
        </ul>
      </div>
    </div>
  );
}
