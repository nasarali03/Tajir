import { Card } from "@/components/ui-tajir/Card";
import { Button } from "@/components/ui-tajir/Button";
import { Input } from "@/components/ui-tajir/Input";
import { Badge } from "@/components/ui-tajir/Badge";
import { Skeleton } from "@/components/ui-tajir/Skeleton";
import { useProducts, useStockMovements, useRecordStockIn } from "@/api/services";
import { useForm } from "react-hook-form";
import { z } from "zod";
import { zodResolver } from "@hookform/resolvers/zod";
import { toast } from "sonner";
import { formatDate } from "@/lib/format";
import { useMemo } from "react";

const schema = z.object({
  productId: z.string().min(1, "Select product"),
  quantity: z.coerce.number().min(1, "Quantity must be positive"),
  cost: z.coerce.number().min(0).optional(),
  supplier: z.string().optional(),
  notes: z.string().optional(),
});
type Form = z.infer<typeof schema>;

function buildStockInNotes(data: Form): string {
  const parts: string[] = [];
  if (data.supplier?.trim()) parts.push(`Supplier: ${data.supplier.trim()}`);
  if (data.cost != null && !Number.isNaN(data.cost) && data.cost > 0) {
    parts.push(`Cost per unit: ${data.cost}`);
  }
  if (data.notes?.trim()) parts.push(data.notes.trim());
  return parts.length > 0 ? parts.join(". ") : "Stock in";
}

export function StockInPage() {
  const { data: products, isLoading: productsLoading } = useProducts();
  const { data: movements, isLoading: movementsLoading } = useStockMovements();
  const recordStockIn = useRecordStockIn();

  const stockInMovements = useMemo(
    () => (movements ?? []).filter((m) => m.type === "Stock In"),
    [movements],
  );

  const {
    register,
    handleSubmit,
    reset,
    formState: { errors, isSubmitting },
  } = useForm<Form>({
    resolver: zodResolver(schema),
  });

  const onSubmit = async (data: Form) => {
    try {
      await recordStockIn.mutateAsync({
        productId: data.productId,
        quantity: data.quantity,
        notes: buildStockInNotes(data),
      });
      toast.success("Stock recorded successfully");
      reset();
    } catch (e: unknown) {
      const err = e as { response?: { data?: { error?: string; detail?: string } } };
      const msg =
        err.response?.data?.error ?? err.response?.data?.detail ?? "Could not record stock entry";
      toast.error(typeof msg === "string" ? msg : "Could not record stock entry");
    }
  };

  return (
    <div className="space-y-6">
      <h1 className="text-xl font-semibold">Record Stock In</h1>

      <Card className="max-w-2xl">
        <form onSubmit={handleSubmit(onSubmit)} className="space-y-3">
          <div>
            <label className="block text-sm font-medium mb-1.5">Product</label>
            {productsLoading ? (
              <Skeleton className="h-10 w-full" />
            ) : (
              <select
                {...register("productId")}
                className="h-10 w-full rounded-lg border border-input bg-surface px-3 text-sm"
              >
                <option value="">Select a product…</option>
                {(products ?? []).map((p) => (
                  <option key={p.id} value={p.id}>
                    {p.name} ({p.unitLabel}) — stock: {p.stock}
                  </option>
                ))}
              </select>
            )}
            {errors.productId && (
              <p className="text-xs text-danger mt-1">{errors.productId.message}</p>
            )}
          </div>
          <Input
            label="Quantity"
            type="number"
            {...register("quantity")}
            error={errors.quantity?.message}
          />
          <Input
            label="Cost per unit (PKR)"
            type="number"
            {...register("cost")}
            error={errors.cost?.message}
          />
          <Input label="Supplier" {...register("supplier")} error={errors.supplier?.message} />
          <div>
            <label className="block text-sm font-medium mb-1.5">Notes</label>
            <textarea
              {...register("notes")}
              className="w-full rounded-lg border border-input p-2 text-sm"
              rows={3}
            />
          </div>
          <Button type="submit" loading={isSubmitting || recordStockIn.isPending} fullWidth>
            Record Stock In
          </Button>
        </form>
      </Card>

      <div>
        <h2 className="text-lg font-semibold mb-3">Recent Stock In</h2>
        <Card className="!p-0 overflow-hidden">
          <table className="w-full text-sm">
            <thead className="bg-muted/60 text-xs uppercase text-muted-foreground">
              <tr>
                <th className="text-left px-4 py-3">Date</th>
                <th className="text-left px-4 py-3">Product</th>
                <th className="text-left px-4 py-3">Quantity</th>
                <th className="text-left px-4 py-3">Notes</th>
                <th className="text-left px-4 py-3">Recorded By</th>
              </tr>
            </thead>
            <tbody>
              {movementsLoading ? (
                <tr>
                  <td colSpan={5} className="p-3">
                    <Skeleton className="h-8" />
                  </td>
                </tr>
              ) : stockInMovements.length === 0 ? (
                <tr>
                  <td colSpan={5} className="px-4 py-8 text-center text-muted-foreground">
                    No stock-in entries yet.
                  </td>
                </tr>
              ) : (
                stockInMovements.map((m) => (
                  <tr key={m.id} className="border-t border-border">
                    <td className="px-4 py-3 text-muted-foreground">{formatDate(m.date)}</td>
                    <td className="px-4 py-3 font-medium">
                      {m.productName}{" "}
                      <Badge variant="active" className="ml-1">
                        In
                      </Badge>
                    </td>
                    <td className="px-4 py-3">{m.qty}</td>
                    <td className="px-4 py-3 text-muted-foreground max-w-xs truncate">
                      {m.notes || "—"}
                    </td>
                    <td className="px-4 py-3 text-muted-foreground">{m.by || "—"}</td>
                  </tr>
                ))
              )}
            </tbody>
          </table>
        </Card>
      </div>
    </div>
  );
}
