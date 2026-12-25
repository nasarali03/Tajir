import { Link } from "react-router-dom";
import { StatCard } from "@/components/ui-tajir/StatCard";
import { Card, CardHeader } from "@/components/ui-tajir/Card";
import { Button } from "@/components/ui-tajir/Button";
import { Badge } from "@/components/ui-tajir/Badge";
import { Table, THead, TH, TBody, TR, TD } from "@/components/ui-tajir/Table";
import { StatSkeleton, TableRowSkeleton } from "@/components/ui-tajir/Skeleton";
import {
  DropdownMenu,
  DropdownMenuContent,
  DropdownMenuItem,
  DropdownMenuSeparator,
  DropdownMenuTrigger,
} from "@/components/ui/dropdown-menu";
import {
  useSuperAdminDashboard,
  useDeactivateTenant,
  useUpdateTenantPermissions,
  type ApiTenant,
} from "@/api/services";
import { DeleteTenantModal, EditPermissionsModal } from "./TenantsListPage";
import { useState } from "react";
import { toast } from "sonner";
import { formatDate, formatPKR } from "@/lib/format";
import {
  Building2,
  CheckCircle,
  Clock,
  TrendingUp,
  Plus,
  FileText,
  Download,
  MoreHorizontal,
} from "lucide-react";

function statusOf(t: ApiTenant) {
  return t.is_active === false ? "inactive" : "active";
}

export function SuperAdminDashboard() {
  const { data, isLoading } = useSuperAdminDashboard();
  const deactivate = useDeactivateTenant();
  const updatePermissions = useUpdateTenantPermissions();
  const [confirmDel, setConfirmDel] = useState<ApiTenant | null>(null);
  const [editPermissions, setEditPermissions] = useState<ApiTenant | null>(null);

  const total = data?.stats.total_tenants ?? 0;
  const active = data?.stats.active_tenants ?? 0;
  const trial = data?.stats.trial_tenants ?? 0;
  const revenue = data?.stats.monthly_revenue ?? 0;
  const recent = data?.recent_tenants ?? [];

  return (
    <div className="space-y-6">
      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
        {isLoading ? (
          <>
            <StatSkeleton />
            <StatSkeleton />
            <StatSkeleton />
            <StatSkeleton />
          </>
        ) : (
          <>
            <StatCard
              label="Total Tenants"
              value={total}
              icon={<Building2 className="size-5" />}
              tone="teal"
            />
            <StatCard
              label="Active Tenants"
              value={active}
              icon={<CheckCircle className="size-5" />}
              tone="green"
            />
            <StatCard
              label="Trial Tenants"
              value={trial}
              icon={<Clock className="size-5" />}
              tone="amber"
            />
            <StatCard
              label="Monthly Revenue"
              value={formatPKR(revenue)}
              icon={<TrendingUp className="size-5" />}
              tone="purple"
            />
          </>
        )}
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-5 gap-6">
        <Card className="lg:col-span-3">
          <CardHeader
            title="Recent Tenants"
            subtitle="Latest businesses onboarded to Tajir."
            action={
              <Link to="/super-admin/tenants" className="text-sm text-brand hover:underline">
                View all
              </Link>
            }
          />
          <Table>
            <THead>
              <tr>
                <TH>Business Name</TH>
                <TH>Owner</TH>
                <TH>Status</TH>
                <TH>Created</TH>
                <TH className="text-right">Actions</TH>
              </tr>
            </THead>
            <TBody>
              {isLoading
                ? Array.from({ length: 5 }).map((_, i) => <TableRowSkeleton key={i} cols={5} />)
                : recent.map((t) => (
                    <TR key={t.id}>
                      <TD className="font-semibold text-brand-soft-foreground">{t.name}</TD>
                      <TD>
                        {t.admin?.first_name} {t.admin?.last_name}
                      </TD>
                      <TD>
                        <Badge variant={statusOf(t)}>{statusOf(t)}</Badge>
                      </TD>
                      <TD className="text-muted-foreground">{formatDate(t.created_at ?? "")}</TD>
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
                            <DropdownMenuItem asChild>
                              <Link
                                to="/super-admin/tenants"
                                className="w-full cursor-pointer"
                              >
                                View Details
                              </Link>
                            </DropdownMenuItem>
                            <DropdownMenuItem
                              className="cursor-pointer"
                              onSelect={() => setEditPermissions(t)}
                            >
                              Edit Permissions
                            </DropdownMenuItem>
                            {statusOf(t) === "active" && (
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
                  ))}
            </TBody>
          </Table>
        </Card>

        <div className="lg:col-span-2 space-y-6">
          <Card>
            <CardHeader title="Quick Actions" />
            <div className="space-y-2.5">
              <Link to="/super-admin/tenants/create">
                <Button fullWidth leftIcon={<Plus className="size-4" />}>
                  Create New Tenant
                </Button>
              </Link>
              <Link to="/super-admin/logs">
                <Button fullWidth variant="secondary" leftIcon={<FileText className="size-4" />}>
                  View System Logs
                </Button>
              </Link>
              <Button fullWidth variant="ghost" leftIcon={<Download className="size-4" />}>
                Export Tenant List
              </Button>
            </div>
          </Card>

          <Card>
            <CardHeader title="System Status" />
            <ul className="space-y-3 text-sm">
              {[
                { label: "API", state: "Online" },
                { label: "Database", state: "Online" },
                { label: "WhatsApp Service", state: "Online" },
              ].map((row) => (
                <li key={row.label} className="flex items-center justify-between">
                  <span className="text-foreground">{row.label}</span>
                  <span className="inline-flex items-center gap-2 text-success font-medium">
                    <span className="size-2 rounded-full bg-success" />
                    {row.state}
                  </span>
                </li>
              ))}
            </ul>
          </Card>
        </div>
      </div>

      <DeleteTenantModal
        tenant={confirmDel}
        loading={deactivate.isPending}
        onClose={() => setConfirmDel(null)}
        onConfirm={(t) =>
          deactivate.mutate(t.id, {
            onSuccess: () => {
              toast.success("Tenant deactivated");
              setConfirmDel(null);
            },
            onError: () => toast.error("Failed to deactivate tenant"),
          })
        }
      />
      <EditPermissionsModal
        tenant={editPermissions}
        loading={updatePermissions.isPending}
        onClose={() => setEditPermissions(null)}
        onSave={(t, permission_codes) =>
          updatePermissions.mutate(
            { id: t.id, permission_codes },
            {
              onSuccess: () => {
                toast.success("Permissions updated");
                setEditPermissions(null);
              },
              onError: () => toast.error("Failed to update permissions"),
            },
          )
        }
      />
    </div>
  );
}
