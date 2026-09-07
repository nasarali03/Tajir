import { Card } from "@/components/ui-tajir/Card";
import { Avatar } from "@/components/ui-tajir/Avatar";
import { Badge } from "@/components/ui-tajir/Badge";
import { Button } from "@/components/ui-tajir/Button";
import { Drawer, Modal } from "@/components/ui-tajir/Modal";
import { Toggle } from "@/components/ui-tajir/Toggle";
import { Input } from "@/components/ui-tajir/Input";
import { Skeleton } from "@/components/ui-tajir/Skeleton";
import {
  useUsers,
  useCreateUser,
  useDeleteUser,
  useUserPermissions,
  useUpdateUserPermissions,
  type ApiUser,
} from "@/api/services";
import { Phone, UserPlus, Trash2 } from "lucide-react";
import { useEffect, useState } from "react";
import { useForm } from "react-hook-form";
import { z } from "zod";
import { zodResolver } from "@hookform/resolvers/zod";
import { toast } from "sonner";

const PERMISSION_GROUPS: Array<{
  group: string;
  items: Array<{ key: string; label: string; desc: string }>;
}> = [
  {
    group: "Billing",
    items: [
      { key: "can_create_bill", label: "Create bills", desc: "Allow creating new bills" },
      { key: "can_view_all_bills", label: "View all bills", desc: "See all billing records" },
      { key: "can_request_correction", label: "Request correction", desc: "Request bill corrections" },
    ],
  },
  {
    group: "Inventory",
    items: [
      { key: "can_view_stock", label: "View stock", desc: "See current inventory levels" },
      { key: "can_record_stock_in", label: "Record stock in", desc: "Record stock arrivals" },
    ],
  },
  {
    group: "Customers & Reports",
    items: [
      { key: "can_manage_customers", label: "Manage customers", desc: "Create and edit customer records" },
      { key: "can_view_balances", label: "View balances", desc: "See customer balances and outstanding amounts" },
      { key: "can_view_reports", label: "View reports", desc: "Access sales and inventory reports" },
    ],
  },
];

const schema = z
  .object({
    first_name: z.string().min(1, "Required"),
    last_name: z.string().min(1, "Required"),
    username: z.string().min(3, "Min 3 chars"),
    phone: z.string().min(7, "Phone required"),
    email: z.string().email("Invalid email"),
    role: z.enum(["user", "manager"]),
    password: z.string().min(6, "Min 6 chars"),
    confirm: z.string(),
  })
  .refine((d) => d.password === d.confirm, { path: ["confirm"], message: "Passwords don't match" });

type Form = z.infer<typeof schema>;

function passStrength(pw: string) {
  let s = 0;
  if (pw.length >= 6) s++;
  if (pw.length >= 10) s++;
  if (/[A-Z]/.test(pw)) s++;
  if (/\d/.test(pw)) s++;
  if (/[^a-zA-Z0-9]/.test(pw)) s++;
  return s;
}

export function WorkersPage() {
  const { data, isLoading, isError, refetch } = useUsers();
  const createUser = useCreateUser();
  const deleteUser = useDeleteUser();
  const [editing, setEditing] = useState<ApiUser | null>(null);
  const [adding, setAdding] = useState(false);

  const {
    register,
    handleSubmit,
    reset,
    watch,
    formState: { errors },
  } = useForm<Form>({
    resolver: zodResolver(schema),
    defaultValues: { role: "user" },
  });
  const pw = watch("password") ?? "";
  const strength = passStrength(pw);

  const onCreate = (v: Form) => {
    createUser.mutate(
      {
        username: v.username,
        password: v.password,
        first_name: v.first_name,
        last_name: v.last_name,
        phone_number: v.phone,
        role: v.role,
        email: v.email,
      },
      {
        onSuccess: () => {
          toast.success("Worker created successfully");
          reset({ role: "user" });
          setAdding(false);
        },
        onError: (err: unknown) => {
          const e = err as { response?: { data?: Record<string, unknown> } };
          const msg = (e?.response?.data &&
            Object.values(e.response.data)
              .flat()
              .filter((v) => typeof v === "string")[0]) as string | undefined;
          toast.error(msg ?? "Could not create worker");
        },
      },
    );
  };

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between gap-4">
        <div>
          <h1 className="text-xl font-semibold">Workers</h1>
          <p className="text-sm text-muted-foreground">{data?.length ?? 0} total</p>
        </div>
        <Button leftIcon={<UserPlus className="size-4" />} onClick={() => setAdding(true)}>
          Add Worker
        </Button>
      </div>

      {isError && (
        <div className="rounded-lg bg-danger-soft border border-danger/30 text-danger px-4 py-3 text-sm flex items-center justify-between">
          <span>Failed to load workers.</span>
          <Button size="sm" variant="secondary" onClick={() => refetch()}>
            Retry
          </Button>
        </div>
      )}

      {isLoading ? (
        <div className="grid grid-cols-1 md:grid-cols-2 xl:grid-cols-3 gap-4">
          {Array.from({ length: 4 }).map((_, i) => (
            <Skeleton key={i} className="h-56" />
          ))}
        </div>
      ) : (data?.length ?? 0) === 0 ? (
        <Card className="text-center !p-10 text-muted-foreground">
          No workers yet. Click <span className="font-medium text-foreground">Add Worker</span> to
          create one.
        </Card>
      ) : (
        <div className="grid grid-cols-1 md:grid-cols-2 xl:grid-cols-3 gap-4">
          {data!.map((w) => {
            const fullName = `${w.first_name ?? ""} ${w.last_name ?? ""}`.trim() || w.username;
            const role = w.role ?? "user";
            return (
              <Card key={w.id} className="p-5">
                <div className="flex items-start justify-between mb-3">
                  <Avatar
                    name={fullName}
                    size={52}
                    className="!bg-brand-soft !text-brand-soft-foreground !text-base"
                  />
                  <Badge variant={w.is_active === false ? "inactive" : "active"}>
                    {w.is_active === false ? "Inactive" : "Active"}
                  </Badge>
                </div>
                <h3 className="font-semibold text-base">{fullName}</h3>
                <Badge variant={role === "manager" ? "purple" : "info"} className="mt-1">
                  {role}
                </Badge>
                {w.phone && (
                  <div className="flex items-center gap-2 text-sm text-muted-foreground mt-3">
                    <Phone className="size-4" /> {w.phone}
                  </div>
                )}
                <div className="text-xs text-muted-foreground mt-3">@{w.username}</div>
                <div className="border-t border-border my-4" />
                <div className="flex gap-2">
                  <Button fullWidth variant="secondary" onClick={() => setEditing(w)}>
                    Permissions
                  </Button>
                  <Button
                    variant="ghost"
                    onClick={() => {
                      if (confirm(`Delete worker ${fullName}?`)) {
                        deleteUser.mutate(w.id, {
                          onSuccess: () => toast.success("Worker deleted"),
                          onError: () => toast.error("Could not delete worker"),
                        });
                      }
                    }}
                    aria-label="Delete worker"
                  >
                    <Trash2 className="size-4 text-danger" />
                  </Button>
                </div>
              </Card>
            );
          })}
        </div>
      )}

      <PermissionsDrawer worker={editing} onClose={() => setEditing(null)} />

      <Modal
        open={adding}
        onClose={() => {
          setAdding(false);
          reset({ role: "user" });
        }}
        title="Add New Worker"
        size="md"
      >
        <form onSubmit={handleSubmit(onCreate)} className="space-y-4">
          <div className="grid grid-cols-2 gap-3">
            <Input
              label="First Name"
              {...register("first_name")}
              error={errors.first_name?.message}
            />
            <Input label="Last Name" {...register("last_name")} error={errors.last_name?.message} />
          </div>
          <Input label="Email" {...register("email")} error={errors.email?.message} />
          <Input label="Username" {...register("username")} error={errors.username?.message} />
          <Input label="Phone" {...register("phone")} error={errors.phone?.message} />
          <div>
            <label className="block text-sm font-medium mb-1.5">Role</label>
            <select
              {...register("role")}
              className="h-10 w-full rounded-lg border border-input bg-surface px-3 text-sm"
            >
              <option value="user">Worker</option>
              <option value="manager">Manager</option>
            </select>
          </div>
          <Input
            label="Password"
            type="password"
            {...register("password")}
            error={errors.password?.message}
          />
          <div className="flex gap-1 h-1.5">
            {Array.from({ length: 5 }).map((_, i) => (
              <div
                key={i}
                className={`flex-1 rounded-full ${i < strength ? (strength <= 2 ? "bg-danger" : strength <= 3 ? "bg-warning" : "bg-success") : "bg-muted"}`}
              />
            ))}
          </div>
          <Input
            label="Confirm Password"
            type="password"
            {...register("confirm")}
            error={errors.confirm?.message}
          />
          <div className="flex gap-2 justify-end pt-2">
            <Button
              type="button"
              variant="ghost"
              onClick={() => {
                setAdding(false);
                reset({ role: "user" });
              }}
            >
              Cancel
            </Button>
            <Button type="submit" loading={createUser.isPending}>
              Create Worker
            </Button>
          </div>
        </form>
      </Modal>
    </div>
  );
}

function PermissionsDrawer({ worker, onClose }: { worker: ApiUser | null; onClose: () => void }) {
  const { data: serverPerms, isLoading } = useUserPermissions(worker?.id ?? null);
  const update = useUpdateUserPermissions();
  const [perms, setPerms] = useState<Record<string, boolean>>({});

  useEffect(() => {
    if (serverPerms) setPerms(serverPerms);
  }, [serverPerms]);

  const save = () => {
    if (!worker) return;
    update.mutate(
      { id: worker.id, permissions: perms },
      {
        onSuccess: () => {
          toast.success("Permissions updated");
          onClose();
        },
        onError: () => toast.error("Could not update permissions"),
      },
    );
  };

  const fullName = worker
    ? `${worker.first_name ?? ""} ${worker.last_name ?? ""}`.trim() || worker.username
    : "";

  return (
    <Drawer
      open={!!worker}
      onClose={() => {
        setPerms({});
        onClose();
      }}
      title={worker ? `${fullName}'s Permissions` : "Permissions"}
      width={420}
    >
      {worker && (
        <div className="flex flex-col h-full">
          <div className="flex items-center gap-3 pb-4 mb-4 border-b">
            <Avatar name={fullName} size={44} />
            <div>
              <div className="font-semibold">{fullName}</div>
              <div className="text-xs text-muted-foreground">
                Toggle permissions for this worker
              </div>
            </div>
          </div>
          <div className="flex-1 space-y-5 overflow-y-auto">
            {isLoading ? (
              <Skeleton className="h-40" />
            ) : (
              PERMISSION_GROUPS.map((g) => (
                <div key={g.group}>
                  <h4 className="text-xs uppercase font-semibold text-muted-foreground mb-2">
                    {g.group}
                  </h4>
                  <div className="space-y-2">
                    {g.items.map((it) => (
                      <div
                        key={it.key}
                        className="flex items-start justify-between gap-3 p-3 rounded-lg border border-border"
                      >
                        <div className="min-w-0">
                          <div className="text-sm font-semibold">{it.label}</div>
                          <div className="text-xs text-muted-foreground">{it.desc}</div>
                        </div>
                        <Toggle
                          checked={!!perms[it.key]}
                          onChange={(v) => setPerms((p) => ({ ...p, [it.key]: v }))}
                        />
                      </div>
                    ))}
                  </div>
                </div>
              ))
            )}
          </div>
          <div className="flex gap-2 justify-end pt-4 border-t mt-4">
            <Button variant="ghost" onClick={onClose}>
              Cancel
            </Button>
            <Button onClick={save} loading={update.isPending}>
              Save Changes
            </Button>
          </div>
        </div>
      )}
    </Drawer>
  );
}
