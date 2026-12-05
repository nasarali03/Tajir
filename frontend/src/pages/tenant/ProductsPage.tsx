import { Card } from "@/components/ui-tajir/Card";
import { Button } from "@/components/ui-tajir/Button";
import { Badge } from "@/components/ui-tajir/Badge";
import { Input } from "@/components/ui-tajir/Input";
import { SearchInput } from "@/components/ui-tajir/SearchInput";
import { Modal, Drawer } from "@/components/ui-tajir/Modal";
import { Skeleton } from "@/components/ui-tajir/Skeleton";
import {
  useProducts,
  useCreateProduct,
  useUpdateProduct,
  useStockMovements,
  type Product,
  type ProductUnitType,
} from "@/api/services";
import { useState, useMemo, useEffect } from "react";
import { Pencil, Plus } from "lucide-react";
import { useForm } from "react-hook-form";
import { z } from "zod";
import { zodResolver } from "@hookform/resolvers/zod";
import { ShowMore, useWindowed } from "@/components/ui-tajir/ShowMore";
import { toast } from "sonner";
import { formatPKR, formatDate } from "@/lib/format";

const schema = z.object({
  name: z.string().min(1),
  category: z.string().min(1),
  unitType: z.enum(["pack", "carton"]), // backend rejects "single"
  unitsPerPack: z.coerce.number().int().min(1),
  piecesPerUnit: z.coerce.number().int().min(1),
  buyPrice: z.coerce.number().min(0),
  sellPrice: z.coerce.number().min(0),
  lowThreshold: z.coerce.number().int().min(0),
  stock: z.coerce.number().int().min(0),
  active: z.boolean(),
});
type Form = z.infer<typeof schema>;

const UNIT_OPTIONS: { value: ProductUnitType; label: string }[] = [
  { value: "carton", label: "Carton" },
  { value: "pack", label: "Pack" },
];

function productToForm(p: Product): Form {
  return {
    name: p.name,
    category: p.category,
    unitType: p.unitType === "single" ? "pack" : p.unitType,
    unitsPerPack: p.unitsPerPack,
    piecesPerUnit: p.piecesPerUnit,
    buyPrice: p.buyPrice,
    sellPrice: p.sellPrice,
    lowThreshold: p.lowThreshold,
    stock: p.stock,
    active: p.active,
  };
}

export function ProductsPage() {
  const { data, isLoading, isError, error } = useProducts();
  const createProduct = useCreateProduct();
  const updateProduct = useUpdateProduct();
  const [search, setSearch] = useState("");
  const [cat, setCat] = useState("");
  const [adding, setAdding] = useState(false);
  const [editing, setEditing] = useState<Product | null>(null);
  const [historyFor, setHistoryFor] = useState<Product | null>(null);
  const formOpen = adding || !!editing;

  const filtered = useMemo(() => {
    return (data ?? []).filter(
      (p) =>
        (!search || p.name.toLowerCase().includes(search.toLowerCase())) &&
        (!cat || p.category === cat),
    );
  }, [data, search, cat]);
  const win = useWindowed(filtered, `${search}|${cat}`);

  const cats = Array.from(new Set((data ?? []).map((p) => p.category).filter(Boolean)));

  const {
    register,
    handleSubmit,
    reset,
    watch,
    formState: { errors, isSubmitting },
  } = useForm<Form>({
    resolver: zodResolver(schema),
    defaultValues: {
      unitType: "carton",
      unitsPerPack: 12,
      piecesPerUnit: 24,
      lowThreshold: 10,
      stock: 0,
      buyPrice: 0,
      sellPrice: 0,
      active: true,
    },
  });

  useEffect(() => {
    if (editing) reset(productToForm(editing));
  }, [editing, reset]);

  const closeForm = () => {
    setAdding(false);
    setEditing(null);
    reset();
  };

  const buy = Number(watch("buyPrice")) || 0;
  const sell = Number(watch("sellPrice")) || 0;
  const margin = buy > 0 ? Math.round(((sell - buy) / buy) * 100) : 0;
  const upp = Number(watch("unitsPerPack")) || 0;
  const ppu = Number(watch("piecesPerUnit")) || 0;
  const unitType = watch("unitType");
  const unitLabel = UNIT_OPTIONS.find((o) => o.value === unitType)?.label ?? "Unit";

  const toPayload = (v: Form) => ({
    name: v.name,
    category: v.category,
    unit_type: v.unitType,
    units_per_pack: v.unitsPerPack,
    packs_per_carton: v.piecesPerUnit,
    buy_price: v.buyPrice,
    sell_price: v.sellPrice,
    low_stock_threshold: v.lowThreshold,
    stock_quantity: v.stock,
    is_active: v.active,
  });

  const onSubmit = async (v: Form) => {
    try {
      if (editing) {
        await updateProduct.mutateAsync({ id: editing.id, ...toPayload(v) });
        toast.success("Product updated");
      } else {
        await createProduct.mutateAsync(toPayload(v));
        toast.success("Product created");
      }
      closeForm();
    } catch (e: unknown) {
      const err = e as { response?: { data?: Record<string, unknown> } };
      const data = err.response?.data;
      const msg =
        (typeof data?.detail === "string" && data.detail) ||
        (typeof data?.error === "string" && data.error) ||
        (editing ? "Failed to update product" : "Failed to create product");
      toast.error(msg);
    }
  };

  return (
    <div className="space-y-5">
      {isError && (
        <p className="text-sm text-danger">
          {(
            error as {
              response?: { data?: { detail?: string } };
              message?: string;
            }
          )?.response?.data?.detail ??
            (error as Error)?.message ??
            "Could not load products."}
        </p>
      )}
      <div className="flex flex-col md:flex-row gap-3 md:items-center md:justify-between">
        <div className="flex flex-1 gap-2">
          <SearchInput value={search} onChange={setSearch} placeholder="Search products…" />
          <select
            value={cat}
            onChange={(e) => setCat(e.target.value)}
            className="h-10 rounded-lg border border-input bg-surface px-3 text-sm"
          >
            <option value="">All categories</option>
            {cats.map((c) => (
              <option key={c} value={c}>
                {c}
              </option>
            ))}
          </select>
        </div>
        <Button
          leftIcon={<Plus className="size-4" />}
          onClick={() => {
            setEditing(null);
            reset({
              name: "",
              category: "",
              unitType: "carton",
              unitsPerPack: 12,
              piecesPerUnit: 24,
              lowThreshold: 10,
              stock: 0,
              buyPrice: 0,
              sellPrice: 0,
              active: true,
            });
            setAdding(true);
          }}
        >
          Add Product
        </Button>
      </div>

      <Card className="!p-0 overflow-hidden">
        <table className="w-full text-sm">
          <thead className="bg-muted/60 text-xs uppercase text-muted-foreground">
            <tr>
              <th className="text-left px-4 py-3">Product Name</th>
              <th className="text-left px-4 py-3">Category</th>
              <th className="text-left px-4 py-3">Unit Type</th>
              <th className="text-left px-4 py-3">Stock (cartons)</th>
              <th className="text-left px-4 py-3">Buy</th>
              <th className="text-left px-4 py-3">Sell</th>
              <th className="text-left px-4 py-3">Status</th>
              <th className="text-right px-4 py-3">Actions</th>
            </tr>
          </thead>
          <tbody>
            {isLoading
              ? Array.from({ length: 5 }).map((_, i) => (
                  <tr key={i}>
                    <td colSpan={8} className="p-3">
                      <Skeleton className="h-8" />
                    </td>
                  </tr>
                ))
              : win.shown.map((p) => {
                  const stockColor =
                    p.stock === 0
                      ? "text-danger"
                      : p.stock <= p.lowThreshold
                        ? "text-warning"
                        : "text-success";
                  return (
                    <tr key={p.id} className="border-t border-border hover:bg-muted/30">
                      <td className="px-4 py-3 font-medium">{p.name}</td>
                      <td className="px-4 py-3 text-muted-foreground">{p.category || "—"}</td>
                      <td className="px-4 py-3 text-xs text-muted-foreground">
                        {p.unitLabel} ({p.unitsPerPack} per pack × {p.piecesPerUnit} packs)
                      </td>
                      <td className={`px-4 py-3 font-semibold ${stockColor}`}>{p.stock} cartons</td>
                      <td className="px-4 py-3">{formatPKR(p.buyPrice)}</td>
                      <td className="px-4 py-3">{formatPKR(p.sellPrice)}</td>
                      <td className="px-4 py-3">
                        <Badge variant={p.active ? "active" : "inactive"}>
                          {p.active ? "Active" : "Inactive"}
                        </Badge>
                      </td>
                      <td className="px-4 py-3 text-right">
                        <div className="flex justify-end gap-1">
                          <Button
                            size="sm"
                            variant="ghost"
                            leftIcon={<Pencil className="size-3.5" />}
                            onClick={() => {
                              setAdding(false);
                              setEditing(p);
                            }}
                          >
                            Edit
                          </Button>
                          <Button size="sm" variant="ghost" onClick={() => setHistoryFor(p)}>
                            History
                          </Button>
                        </div>
                      </td>
                    </tr>
                  );
                })}
            {!isLoading && filtered.length === 0 && (
              <tr>
                <td colSpan={8} className="px-4 py-8 text-center text-muted-foreground">
                  No products found.
                </td>
              </tr>
            )}
          </tbody>
        </table>
        <ShowMore remaining={win.remaining} onClick={win.more} />
      </Card>

      <Modal open={formOpen} onClose={closeForm} title={editing ? "Edit Product" : "Add Product"} size="lg">
        <form onSubmit={handleSubmit(onSubmit)} className="space-y-3">
          <Input label="Product Name" {...register("name")} error={errors.name?.message} />
          <Input
            label="Category"
            list="cats"
            {...register("category")}
            error={errors.category?.message}
          />
          <datalist id="cats">
            {cats.map((c) => (
              <option key={c} value={c} />
            ))}
          </datalist>
          <div className="rounded-lg border border-border p-3">
            <h4 className="text-sm font-semibold mb-2">Unit Type</h4>
            <div className="grid grid-cols-3 gap-2">
              <div>
                <label className="block text-sm font-medium mb-1.5">Unit</label>
                <select
                  {...register("unitType")}
                  className="h-10 w-full rounded-lg border border-input bg-surface px-3 text-sm"
                >
                  {UNIT_OPTIONS.map((o) => (
                    <option key={o.value} value={o.value}>
                      {o.label}
                    </option>
                  ))}
                </select>
              </div>
              <Input label="Units per pack" type="number" {...register("unitsPerPack")} />
              <Input label="Packs per carton" type="number" {...register("piecesPerUnit")} />
            </div>
            <p className="text-xs text-muted-foreground mt-2">
              Stock is tracked in whole cartons. Pack sales reduce inventory by whole cartons.
            </p>
            <p className="text-xs text-muted-foreground mt-1">
              1 {unitLabel} = {upp} units/pack × {ppu} packs
            </p>
          </div>
          <div className="grid grid-cols-2 gap-3">
            <Input label="Buy Price (PKR / pack)" type="number" {...register("buyPrice")} />
            <Input
              label={`Sell Price (PKR / pack) (Margin: ${margin}%)`}
              type="number"
              {...register("sellPrice")}
            />
          </div>
          <div className="grid grid-cols-2 gap-3">
            <Input label="Low Stock Threshold (cartons)" type="number" {...register("lowThreshold")} />
            <Input
              label={editing ? "Stock Quantity (cartons)" : "Initial Stock (cartons)"}
              type="number"
              {...register("stock")}
            />
          </div>
          <label className="flex items-center gap-2 text-sm">
            <input type="checkbox" className="rounded border-input" {...register("active")} />
            Active product
          </label>
          <div className="flex justify-end gap-2 pt-2">
            <Button variant="ghost" type="button" onClick={closeForm}>
              Cancel
            </Button>
            <Button
              type="submit"
              loading={
                isSubmitting || createProduct.isPending || updateProduct.isPending
              }
            >
              {editing ? "Save Changes" : "Create Product"}
            </Button>
          </div>
        </form>
      </Modal>

      <StockHistoryDrawer product={historyFor} onClose={() => setHistoryFor(null)} />
    </div>
  );
}

function StockHistoryDrawer({
  product,
  onClose,
}: {
  product: Product | null;
  onClose: () => void;
}) {
  const { data, isLoading } = useStockMovements(product?.id ?? null);

  return (
    <Drawer open={!!product} onClose={onClose} title={product?.name ?? ""} width={400}>
      {isLoading && <Skeleton className="h-16 mb-3" />}
      <ul className="space-y-3">
        {(data ?? []).map((m) => (
          <li
            key={m.id}
            className="flex items-start gap-3 pb-3 border-b border-border last:border-0"
          >
            <div className="text-xs text-muted-foreground whitespace-nowrap min-w-[80px]">
              {formatDate(m.date)}
            </div>
            <div className="flex-1">
              <Badge
                variant={m.type === "Stock In" ? "active" : m.type === "Sale" ? "info" : "warning"}
              >
                {m.type}
              </Badge>
              <div className="text-sm mt-1">
                Qty: <span className="font-semibold">{m.qty} cartons</span>
              </div>
              <div className="text-xs text-muted-foreground">By {m.by}</div>
              {m.notes && <div className="text-xs text-muted-foreground mt-0.5">{m.notes}</div>}
            </div>
          </li>
        ))}
        {!isLoading && (data ?? []).length === 0 && (
          <p className="text-sm text-muted-foreground">No stock movements yet.</p>
        )}
      </ul>
    </Drawer>
  );
}
