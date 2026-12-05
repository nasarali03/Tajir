import { Card } from "@/components/ui-tajir/Card";
import { Button } from "@/components/ui-tajir/Button";
import { Badge } from "@/components/ui-tajir/Badge";
import { Input } from "@/components/ui-tajir/Input";
import { SearchInput } from "@/components/ui-tajir/SearchInput";
import { Drawer, Modal } from "@/components/ui-tajir/Modal";
import { Skeleton } from "@/components/ui-tajir/Skeleton";
import {
  useCustomers,
  useCreateCustomer,
  useCustomerLedger,
  useRecordCustomerPayment,
  type Customer,
} from "@/api/services";
import { useState, useMemo } from "react";
import { UserPlus } from "lucide-react";
import { useForm } from "react-hook-form";
import { z } from "zod";
import { zodResolver } from "@hookform/resolvers/zod";
import { ShowMore, useWindowed } from "@/components/ui-tajir/ShowMore";
import { toast } from "sonner";
import { formatPKR, formatDate } from "@/lib/format";

const schema = z.object({
  name: z.string().min(1),
  phone: z.string().min(7),
  area: z.string().optional(),
  creditLimit: z.coerce.number().min(0),
});
type Form = z.infer<typeof schema>;

const paySchema = z.object({
  amount: z.coerce.number().min(1),
  notes: z.string().optional(),
});
type PayForm = z.infer<typeof paySchema>;

export function CustomersPage() {
  const { data, isLoading, isError, error } = useCustomers();
  const createCustomer = useCreateCustomer();
  const [search, setSearch] = useState("");
  const [adding, setAdding] = useState(false);
  const [ledger, setLedger] = useState<Customer | null>(null);
  const [paying, setPaying] = useState<Customer | null>(null);

  const filtered = useMemo(
    () =>
      (data ?? []).filter(
        (c) =>
          !search ||
          c.name.toLowerCase().includes(search.toLowerCase()) ||
          c.phone.includes(search),
      ),
    [data, search],
  );
  const win = useWindowed(filtered, search);
  const totalOutstanding = (data ?? []).reduce((s, c) => s + c.outstanding, 0);

  const {
    register,
    handleSubmit,
    reset,
    formState: { errors, isSubmitting },
  } = useForm<Form>({ resolver: zodResolver(schema) });

  const onCreate = async (v: Form) => {
    try {
      await createCustomer.mutateAsync({
        name: v.name,
        phone: v.phone,
        area: v.area ?? "",
        credit_limit: v.creditLimit,
        is_active: true,
      });
      toast.success("Customer added");
      reset();
      setAdding(false);
    } catch (e: unknown) {
      const msg =
        (e as { response?: { data?: { detail?: string } } })?.response?.data?.detail ??
        "Failed to add customer";
      toast.error(typeof msg === "string" ? msg : "Failed to add customer");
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
            "Could not load customers."}
        </p>
      )}
      <div className="flex flex-col md:flex-row gap-3 md:items-center md:justify-between">
        <div className="flex flex-1 gap-3 items-center">
          <SearchInput value={search} onChange={setSearch} placeholder="Search customers…" />
          <span className="hidden md:inline-flex items-center gap-2 px-3 py-1.5 rounded-full bg-danger-soft text-danger text-sm font-semibold">
            Total outstanding: {formatPKR(totalOutstanding)}
          </span>
        </div>
        <Button leftIcon={<UserPlus className="size-4" />} onClick={() => setAdding(true)}>
          Add Customer
        </Button>
      </div>

      <Card className="!p-0 overflow-hidden">
        <table className="w-full text-sm">
          <thead className="bg-muted/60 text-xs uppercase text-muted-foreground">
            <tr>
              <th className="text-left px-4 py-3">Customer</th>
              <th className="text-left px-4 py-3">Phone</th>
              <th className="text-left px-4 py-3">Area</th>
              <th className="text-left px-4 py-3">Credit Limit</th>
              <th className="text-left px-4 py-3">Outstanding</th>
              <th className="text-left px-4 py-3">Added</th>
              <th className="text-left px-4 py-3">Status</th>
              <th className="text-right px-4 py-3">Actions</th>
            </tr>
          </thead>
          <tbody>
            {isLoading
              ? Array.from({ length: 4 }).map((_, i) => (
                  <tr key={i}>
                    <td colSpan={8} className="p-3">
                      <Skeleton className="h-8" />
                    </td>
                  </tr>
                ))
              : win.shown.map((c) => (
                  <tr key={c.id} className="border-t border-border hover:bg-muted/30">
                    <td className="px-4 py-3 font-medium">{c.name}</td>
                    <td className="px-4 py-3 text-muted-foreground">{c.phone}</td>
                    <td className="px-4 py-3">{c.area || "—"}</td>
                    <td className="px-4 py-3">{formatPKR(c.creditLimit)}</td>
                    <td
                      className={`px-4 py-3 font-semibold ${c.outstanding > 0 ? "text-danger" : "text-success"}`}
                    >
                      {formatPKR(c.outstanding)}
                    </td>
                    <td className="px-4 py-3 text-muted-foreground">{formatDate(c.createdAt)}</td>
                    <td className="px-4 py-3">
                      <Badge variant={c.active ? "active" : "inactive"}>
                        {c.active ? "Active" : "Inactive"}
                      </Badge>
                    </td>
                    <td className="px-4 py-3 text-right space-x-1">
                      <Button size="sm" variant="ghost" onClick={() => setLedger(c)}>
                        Ledger
                      </Button>
                      <Button size="sm" variant="secondary" onClick={() => setPaying(c)}>
                        Payment
                      </Button>
                    </td>
                  </tr>
                ))}
            {!isLoading && filtered.length === 0 && (
              <tr>
                <td colSpan={8} className="px-4 py-8 text-center text-muted-foreground">
                  No customers found.
                </td>
              </tr>
            )}
          </tbody>
        </table>
        <ShowMore remaining={win.remaining} onClick={win.more} />
      </Card>

      <Modal
        open={adding}
        onClose={() => {
          setAdding(false);
          reset();
        }}
        title="Add Customer"
      >
        <form onSubmit={handleSubmit(onCreate)} className="space-y-3">
          <Input label="Name" {...register("name")} error={errors.name?.message} />
          <Input label="Phone" {...register("phone")} error={errors.phone?.message} />
          <Input label="Area" {...register("area")} error={errors.area?.message} />
          <Input
            label="Credit Limit (PKR)"
            type="number"
            {...register("creditLimit")}
            error={errors.creditLimit?.message}
          />
          <div className="flex justify-end gap-2 pt-2">
            <Button
              variant="ghost"
              type="button"
              onClick={() => {
                setAdding(false);
                reset();
              }}
            >
              Cancel
            </Button>
            <Button type="submit" loading={isSubmitting || createCustomer.isPending}>
              Add Customer
            </Button>
          </div>
        </form>
      </Modal>

      <LedgerDrawer customer={ledger} onClose={() => setLedger(null)} />
      <PaymentModal customer={paying} onClose={() => setPaying(null)} />
    </div>
  );
}

function LedgerDrawer({ customer, onClose }: { customer: Customer | null; onClose: () => void }) {
  const [tab, setTab] = useState<"trx" | "pay" | "det">("trx");
  const { data, isLoading } = useCustomerLedger(customer?.id ?? null);
  const ledger = data?.ledger ?? [];
  const transactions = ledger.filter((e) => e.type === "bill");
  const payments = ledger.filter((e) => e.type === "payment");
  const activeCustomer = data?.customer ?? customer;

  return (
    <Drawer open={!!customer} onClose={onClose} title={activeCustomer?.name ?? ""} width={480}>
      {activeCustomer && (
        <>
          <div className="pb-4 mb-4 border-b">
            <div className="text-sm text-muted-foreground">{activeCustomer.phone}</div>
            <div
              className={`mt-2 text-2xl font-bold ${activeCustomer.outstanding > 0 ? "text-danger" : "text-success"}`}
            >
              {formatPKR(activeCustomer.outstanding)}
            </div>
            <div className="text-xs text-muted-foreground">Outstanding balance</div>
          </div>
          <div className="flex gap-1 border-b border-border mb-4">
            {(["trx", "pay", "det"] as const).map((t) => (
              <button
                key={t}
                onClick={() => setTab(t)}
                className={`px-4 py-2 text-sm font-medium border-b-2 transition ${tab === t ? "border-brand text-brand" : "border-transparent text-muted-foreground"}`}
              >
                {t === "trx" ? "Transactions" : t === "pay" ? "Payments" : "Details"}
              </button>
            ))}
          </div>
          {tab === "trx" && (
            <div className="space-y-2">
              {isLoading && <Skeleton className="h-16" />}
              {!isLoading && transactions.length === 0 && (
                <p className="text-sm text-muted-foreground">No transactions yet.</p>
              )}
              {transactions.map((entry, i) => (
                <div
                  key={`${entry.date}-${i}`}
                  className="flex justify-between items-center p-3 rounded-lg border border-border"
                >
                  <div>
                    <div className="font-medium text-sm">{entry.description}</div>
                    <div className="text-xs text-muted-foreground">{formatDate(entry.date)}</div>
                  </div>
                  <div className="text-right">
                    <div className="font-semibold">{formatPKR(entry.amount)}</div>
                    <div className="text-xs text-muted-foreground">
                      Bal: {formatPKR(entry.balance)}
                    </div>
                  </div>
                </div>
              ))}
            </div>
          )}
          {tab === "pay" && (
            <div className="space-y-2">
              {isLoading && <Skeleton className="h-16" />}
              {!isLoading && payments.length === 0 && (
                <div className="text-sm text-muted-foreground">No payments recorded yet.</div>
              )}
              {payments.map((entry, i) => (
                <div
                  key={`${entry.date}-${i}`}
                  className="flex justify-between items-center p-3 rounded-lg border border-border"
                >
                  <div>
                    <div className="font-medium text-sm">{entry.description}</div>
                    <div className="text-xs text-muted-foreground">{formatDate(entry.date)}</div>
                  </div>
                  <div className="font-semibold text-success">
                    {formatPKR(Math.abs(entry.amount))}
                  </div>
                </div>
              ))}
            </div>
          )}
          {tab === "det" && (
            <div className="space-y-2 text-sm">
              <div>
                <span className="text-muted-foreground">Name:</span>{" "}
                <span className="font-medium">{activeCustomer.name}</span>
              </div>
              <div>
                <span className="text-muted-foreground">Phone:</span>{" "}
                <span className="font-medium">{activeCustomer.phone}</span>
              </div>
              <div>
                <span className="text-muted-foreground">Area:</span>{" "}
                <span className="font-medium">{activeCustomer.area || "—"}</span>
              </div>
              <div>
                <span className="text-muted-foreground">Credit Limit:</span>{" "}
                <span className="font-medium">{formatPKR(activeCustomer.creditLimit)}</span>
              </div>
              <div>
                <span className="text-muted-foreground">Available Credit:</span>{" "}
                <span className="font-medium">{formatPKR(activeCustomer.availableCredit)}</span>
              </div>
              <div>
                <span className="text-muted-foreground">Added:</span>{" "}
                <span className="font-medium">{formatDate(activeCustomer.createdAt)}</span>
              </div>
            </div>
          )}
        </>
      )}
    </Drawer>
  );
}

function PaymentModal({ customer, onClose }: { customer: Customer | null; onClose: () => void }) {
  const recordPayment = useRecordCustomerPayment();
  const {
    register,
    handleSubmit,
    reset,
    formState: { errors, isSubmitting },
  } = useForm<PayForm>({ resolver: zodResolver(paySchema) });

  const onSave = async (v: PayForm) => {
    if (!customer) return;
    try {
      await recordPayment.mutateAsync({
        customerId: customer.id,
        amount: v.amount,
        notes: v.notes,
      });
      toast.success("Payment recorded");
      reset();
      onClose();
    } catch (e: unknown) {
      const err = e as { response?: { data?: { error?: string; detail?: string } } };
      const msg =
        err.response?.data?.error ?? err.response?.data?.detail ?? "Failed to record payment";
      toast.error(typeof msg === "string" ? msg : "Failed to record payment");
    }
  };

  return (
    <Modal
      open={!!customer}
      onClose={() => {
        reset();
        onClose();
      }}
      title="Record Payment"
    >
      {customer && (
        <form onSubmit={handleSubmit(onSave)} className="space-y-3">
          <div className="p-3 rounded-lg bg-muted">
            <div className="text-sm font-semibold">{customer.name}</div>
            <div className="text-xs text-muted-foreground">
              Current balance:{" "}
              <span className="text-danger font-semibold">{formatPKR(customer.outstanding)}</span>
            </div>
          </div>
          <Input
            label="Amount (PKR)"
            type="number"
            {...register("amount")}
            error={errors.amount?.message}
          />
          <div>
            <label className="block text-sm font-medium mb-1.5">Notes</label>
            <textarea
              {...register("notes")}
              className="w-full rounded-lg border border-input p-2 text-sm"
              rows={3}
            />
          </div>
          <div className="flex justify-end gap-2 pt-2">
            <Button
              variant="ghost"
              type="button"
              onClick={() => {
                reset();
                onClose();
              }}
            >
              Cancel
            </Button>
            <Button type="submit" loading={isSubmitting || recordPayment.isPending}>
              Record Payment
            </Button>
          </div>
        </form>
      )}
    </Modal>
  );
}
