import { useMemo, useState, useEffect } from "react";
import { Link } from "react-router-dom";
import { Badge } from "@/components/ui-tajir/Badge";
import { Button } from "@/components/ui-tajir/Button";
import { SearchInput } from "@/components/ui-tajir/SearchInput";
import { Avatar } from "@/components/ui-tajir/Avatar";
import { Table, THead, TH, TBody, TR, TD } from "@/components/ui-tajir/Table";
import { Modal, Drawer } from "@/components/ui-tajir/Modal";
import {
  DropdownMenu,
  DropdownMenuContent,
  DropdownMenuItem,
  DropdownMenuSeparator,
  DropdownMenuTrigger,
} from "@/components/ui/dropdown-menu";
import {
  useTenants,
  useDeactivateTenant,
  useUpdateTenant,
  useUpdateTenantPermissions,
  usePermissionsCatalog,
  type ApiTenant,
} from "@/api/services";
import { formatDate } from "@/lib/format";
import { cn } from "@/lib/utils";
import { Plus, MoreHorizontal, AlertTriangle } from "lucide-react";
import { toast } from "sonner";

type FilterValue = "All" | "active" | "inactive";
const FILTERS: FilterValue[] = ["All", "active", "inactive"];
const PAGE = 8;

function statusOf(t: ApiTenant): "active" | "inactive" {
  return t.is_active === false ? "inactive" : "active";
}

export function TenantsListPage() {
  const { data, isLoading, isError, refetch } = useTenants();
  const deactivate = useDeactivateTenant();
  const update = useUpdateTenant();
  const updatePermissions = useUpdateTenantPermissions();

  const [search, setSearch] = useState("");
  const [filter, setFilter] = useState<FilterValue>("All");
  const [page, setPage] = useState(1);
  const [selected, setSelected] = useState<ApiTenant | null>(null);
  const [confirmDel, setConfirmDel] = useState<ApiTenant | null>(null);
  const [editPermissions, setEditPermissions] = useState<ApiTenant | null>(null);

  const filtered = useMemo(() => {
    const list = data ?? [];
    return list.filter((t) => {
      const matchSearch =
        !search ||
        (t.name ?? "").toLowerCase().includes(search.toLowerCase()) ||
        (t.admin?.email ?? "").toLowerCase().includes(search.toLowerCase());
      const matchFilter = filter === "All" || statusOf(t) === filter;
      return matchSearch && matchFilter;
    });
  }, [data, search, filter]);

  const pageCount = Math.max(1, Math.ceil(filtered.length / PAGE));
  const rows = filtered.slice((page - 1) * PAGE, page * PAGE);

  return (
    <div className="space-y-5">
      <div className="flex flex-col md:flex-row md:items-center md:justify-between gap-3">
        <div className="flex items-center gap-3">
          <h2 className="text-xl font-semibold">All Tenants</h2>
          <span className="inline-flex items-center px-2.5 py-1 rounded-full bg-brand-soft text-brand-soft-foreground text-xs font-medium">
            {filtered.length}
          </span>
        </div>
        <div className="flex items-center gap-3 w-full md:w-auto">
          <div className="flex-1 md:w-72">
            <SearchInput
              value={search}
              onChange={setSearch}
              placeholder="Search by name or email..."
            />
          </div>
          <Link to="/super-admin/tenants/create">
            <Button leftIcon={<Plus className="size-4" />}>Create Tenant</Button>
          </Link>
        </div>
      </div>

      <div className="flex flex-wrap gap-2">
        {FILTERS.map((f) => (
          <button
            key={f}
            onClick={() => {
              setFilter(f);
              setPage(1);
            }}
            className={cn(
              "px-3.5 py-1.5 rounded-full text-sm font-medium border transition-colors capitalize",
              filter === f
                ? "bg-brand text-brand-foreground border-brand"
                : "bg-surface text-muted-foreground border-border hover:text-foreground",
            )}
          >
            {f}
          </button>
        ))}
      </div>

      {isError && (
        <div className="rounded-lg bg-danger-soft border border-danger/30 text-danger px-4 py-3 text-sm flex items-center justify-between">
          <span>Failed to load tenants. Check your API connection.</span>
          <Button size="sm" variant="secondary" onClick={() => refetch()}>
            Retry
          </Button>
        </div>
      )}

      <Table>
        <THead>
          <tr>
            <TH>#</TH>
            <TH>Business Name</TH>
            <TH>Admin Email</TH>
            <TH>Slug</TH>
            <TH>Status</TH>
            <TH>Created</TH>
            <TH className="text-right">Actions</TH>
          </tr>
        </THead>
        <TBody>
          {isLoading
            ? Array.from({ length: 6 }).map((_, i) => (
                <tr key={i} className="border-b border-border">
                  {Array.from({ length: 7 }).map((_, j) => (
                    <td key={j} className="px-4 py-3">
                      <div className="h-4 bg-muted rounded animate-pulse w-3/4" />
                    </td>
                  ))}
                </tr>
              ))
            : rows.map((t, i) => {
                const status = statusOf(t);
                return (
                  <TR key={t.id}>
                    <TD className="text-muted-foreground">{(page - 1) * PAGE + i + 1}</TD>
                    <TD className="font-semibold text-brand-soft-foreground">{t.name}</TD>
                    <TD>
                      <span className="inline-flex items-center gap-2">
                        <Avatar name={t.admin?.email ?? t.name} size={28} variant="soft" />
                        {t.admin?.email ?? "—"}
                      </span>
                    </TD>
                    <TD className="text-muted-foreground">{t.slug ?? "—"}</TD>
                    <TD>
                      <Badge variant={status === "active" ? "active" : "inactive"}>{status}</Badge>
                    </TD>
                    <TD className="text-muted-foreground">
                      {t.created_at ? formatDate(t.created_at) : "—"}
                    </TD>
                    <TD className="text-right">
                      <DropdownMenu>
                        <DropdownMenuTrigger asChild>
                          <button
                            className="p-1.5 rounded-md hover:bg-muted text-muted-foreground inline-flex items-center justify-center"
                            aria-label="Open tenant actions"
                          >
                            <MoreHorizontal className="size-4" />
                          </button>
                        </DropdownMenuTrigger>
                        <DropdownMenuContent align="end" sideOffset={6} className="w-48">
                          <DropdownMenuItem
                            className="cursor-pointer"
                            onSelect={() => setSelected(t)}
                          >
                            View Details
                          </DropdownMenuItem>
                          {status !== "active" && (
                          <DropdownMenuItem
                            className="cursor-pointer"
                            onSelect={() => {
                              update.mutate(
                                { id: t.id, is_active: !(t.is_active !== false) },
                                { onSuccess: () => toast.success("Tenant updated") },
                              );
                            }}
                          >
                            Activate
                          </DropdownMenuItem>
                          )}
                          <DropdownMenuSeparator />
                          <DropdownMenuItem
                            className="cursor-pointer"
                            onSelect={() => setEditPermissions(t)}
                          >
                            Edit Permissions
                          </DropdownMenuItem>
                          {status === "active" && (
                            <>
                              <DropdownMenuSeparator />
                              <DropdownMenuItem
                                className="cursor-pointer text-danger focus:text-danger"
                                onSelect={() => setConfirmDel(t)}
                              >
                                Deactivate
                              </DropdownMenuItem>
                            </>
                          )}
                        </DropdownMenuContent>
                      </DropdownMenu>
                    </TD>
                  </TR>
                );
              })}
        </TBody>
      </Table>

      {!isLoading && filtered.length === 0 && !isError && (
        <div className="text-center py-12 text-muted-foreground text-sm">No tenants found.</div>
      )}

      <div className="flex items-center justify-between">
        <p className="text-sm text-muted-foreground">
          Showing {rows.length === 0 ? 0 : (page - 1) * PAGE + 1}–{(page - 1) * PAGE + rows.length}{" "}
          of {filtered.length}
        </p>
        <div className="flex items-center gap-1">
          <Button
            variant="ghost"
            size="sm"
            disabled={page === 1}
            onClick={() => setPage((p) => p - 1)}
          >
            Previous
          </Button>
          {Array.from({ length: pageCount }).map((_, i) => (
            <button
              key={i}
              onClick={() => setPage(i + 1)}
              className={cn(
                "size-8 rounded-md text-sm font-medium",
                page === i + 1 ? "bg-brand text-white" : "text-muted-foreground hover:bg-muted",
              )}
            >
              {i + 1}
            </button>
          ))}
          <Button
            variant="ghost"
            size="sm"
            disabled={page === pageCount}
            onClick={() => setPage((p) => p + 1)}
          >
            Next
          </Button>
        </div>
      </div>

      <TenantDetailDrawer
        tenant={selected}
        onClose={() => setSelected(null)}
        onDeactivate={(t) => {
          setSelected(null);
          setConfirmDel(t);
        }}
      />
      <DeleteTenantModal
        tenant={confirmDel}
        loading={deactivate.isPending}
        onClose={() => setConfirmDel(null)}
        onConfirm={(t) => {
          deactivate.mutate(t.id, {
            onSuccess: () => {
              toast.success("Tenant deactivated");
              setConfirmDel(null);
            },
            onError: () => toast.error("Failed to deactivate tenant"),
          });
        }}
      />
      <EditPermissionsModal
        tenant={editPermissions}
        loading={updatePermissions.isPending}
        onClose={() => setEditPermissions(null)}
        onSave={(t, permissions) => {
          updatePermissions.mutate(
            { id: t.id, permission_codes: permissions },
            {
              onSuccess: () => {
                toast.success("Permissions updated");
                setEditPermissions(null);
              },
              onError: () => toast.error("Failed to update permissions"),
            },
          );
        }}
      />
    </div>
  );
}

function TenantDetailDrawer({
  tenant,
  onClose,
  onDeactivate,
}: {
  tenant: ApiTenant | null;
  onClose: () => void;
  onDeactivate: (t: ApiTenant) => void;
}) {
  return (
    <Drawer open={!!tenant} onClose={onClose} title={tenant?.name ?? "Tenant"}>
      {tenant && (
        <div className="space-y-6">
          <Section title="Business Info">
            <Field label="Name" value={tenant.name} />
            <Field label="Slug" value={tenant.slug ?? "—"} />
            <Field label="Description" value={tenant.description ?? "—"} />
            <Field
              label="Created"
              value={tenant.created_at ? formatDate(tenant.created_at) : "—"}
            />
            <Field
              label="Status"
              value={
                <Badge variant={statusOf(tenant) === "active" ? "active" : "inactive"}>
                  {statusOf(tenant)}
                </Badge>
              }
            />
          </Section>

          {tenant.admin && (
            <Section title="Tenant Admin">
              <div className="flex items-center gap-3 mb-3">
                <Avatar name={tenant.admin.email} size={44} />
                <div>
                  <div className="font-medium">
                    {tenant.admin.first_name} {tenant.admin.last_name}
                  </div>
                  <div className="text-sm text-muted-foreground">{tenant.admin.email}</div>
                  {tenant.admin.phone_number && (
                    <div className="text-sm text-muted-foreground">{tenant.admin.phone_number}</div>
                  )}
                </div>
              </div>
            </Section>
          )}

          <div className="rounded-xl border border-danger/30 bg-danger-soft/40 p-4">
            <h4 className="font-semibold text-danger flex items-center gap-2">
              <AlertTriangle className="size-4" /> Danger Zone
            </h4>
            <p className="text-sm text-muted-foreground mt-1">
              Deactivating will remove this tenant's access immediately.
            </p>
            <div className="mt-3 flex gap-2">
              <Button size="sm" variant="danger" onClick={() => onDeactivate(tenant)}>
                Deactivate
              </Button>
            </div>
          </div>
        </div>
      )}
    </Drawer>
  );
}

function Section({ title, children }: { title: string; children: React.ReactNode }) {
  return (
    <section>
      <h4 className="label-tiny mb-2.5">{title}</h4>
      <div className="space-y-2">{children}</div>
    </section>
  );
}
function Field({ label, value }: { label: string; value: React.ReactNode }) {
  return (
    <div className="flex justify-between gap-4 text-sm">
      <span className="text-muted-foreground">{label}</span>
      <span className="text-right text-foreground">{value}</span>
    </div>
  );
}

export function DeleteTenantModal({
  tenant,
  onClose,
  onConfirm,
  loading,
}: {
  tenant: ApiTenant | null;
  onClose: () => void;
  onConfirm: (t: ApiTenant) => void;
  loading: boolean;
}) {
  const [confirm, setConfirm] = useState("");
  const matches = !!tenant && confirm.trim() === tenant.name;
  return (
    <Modal
      open={!!tenant}
      onClose={() => {
        setConfirm("");
        onClose();
      }}
      title="Deactivate Tenant?"
      footer={
        <div className="flex justify-end gap-2">
          <Button
            variant="ghost"
            onClick={() => {
              setConfirm("");
              onClose();
            }}
          >
            Cancel
          </Button>
          <Button
            variant="danger"
            disabled={!matches || loading}
            loading={loading}
            onClick={() => tenant && onConfirm(tenant)}
          >
            Deactivate
          </Button>
        </div>
      }
    >
      <div className="flex gap-3">
        <div className="size-10 rounded-full bg-danger-soft text-danger grid place-items-center shrink-0">
          <AlertTriangle className="size-5" />
        </div>
        <div className="flex-1">
          <p className="text-sm text-muted-foreground">
            This will deactivate the tenant. The tenant admin and users will lose access, but data
            will be preserved.
          </p>
          {tenant && (
            <div className="mt-4">
              <label className="text-sm font-medium">
                Type <span className="text-foreground font-semibold">{tenant.name}</span> to confirm
              </label>
              <input
                value={confirm}
                onChange={(e) => setConfirm(e.target.value)}
                className="mt-1 h-10 w-full rounded-lg border border-input px-3 text-sm focus:outline-none focus:ring-2 focus:ring-danger focus:border-danger"
              />
            </div>
          )}
        </div>
      </div>
    </Modal>
  );
}

export function EditPermissionsModal({
  tenant,
  onClose,
  onSave,
  loading,
}: {
  tenant: ApiTenant | null;
  onClose: () => void;
  onSave: (t: ApiTenant, permissions: string[]) => void;
  loading: boolean;
}) {
  const [selectedPermissions, setSelectedPermissions] = useState<string[]>([]);
  const { data: availablePermissions = [], isLoading: permissionsLoading } =
    usePermissionsCatalog();

  // Initialize with current permissions when tenant changes
  useEffect(() => {
    if (tenant?.permissions) {
      setSelectedPermissions(tenant.permissions.map((p) => p.permission_code));
    } else {
      setSelectedPermissions([]);
    }
  }, [tenant]);

  const handlePermissionChange = (code: string, checked: boolean) => {
    if (checked) {
      setSelectedPermissions((prev) => [...prev, code]);
    } else {
      setSelectedPermissions((prev) => prev.filter((p) => p !== code));
    }
  };

  return (
    <Modal
      open={!!tenant}
      onClose={onClose}
      title={`Edit Permissions - ${tenant?.name}`}
      footer={
        <div className="flex justify-end gap-2">
          <Button variant="ghost" onClick={onClose}>
            Cancel
          </Button>
          <Button loading={loading} onClick={() => tenant && onSave(tenant, selectedPermissions)}>
            Save Changes
          </Button>
        </div>
      }
    >
      <div className="space-y-4">
        <p className="text-sm text-muted-foreground">
          Select the permissions to assign to this tenant's admin.
        </p>
        <div className="space-y-3">
          {permissionsLoading && (
            <p className="text-sm text-muted-foreground">Loading permissions…</p>
          )}
          {!permissionsLoading && availablePermissions.length === 0 && (
            <p className="text-sm text-muted-foreground">No permissions available.</p>
          )}
          {availablePermissions.map((perm) => (
            <label key={perm.code} className="flex items-center gap-3">
              <input
                type="checkbox"
                checked={selectedPermissions.includes(perm.code)}
                onChange={(e) => handlePermissionChange(perm.code, e.target.checked)}
                className="rounded border-border"
              />
              <span className="text-sm">{perm.name}</span>
            </label>
          ))}
        </div>
      </div>
    </Modal>
  );
}
