import { Card } from "@/components/ui-tajir/Card";
import { Button } from "@/components/ui-tajir/Button";
import { Input } from "@/components/ui-tajir/Input";
import { Toggle } from "@/components/ui-tajir/Toggle";
import { Skeleton } from "@/components/ui-tajir/Skeleton";
import { Avatar } from "@/components/ui-tajir/Avatar";
import { useEffect, useState } from "react";
import { toast } from "sonner";
import { cn } from "@/lib/utils";
import { useNavigate } from "react-router-dom";
import { useProfile, logoutRequest } from "@/api/services";
import { auth } from "@/lib/auth";
import { LogOut, Mail, Phone, User2, AlertTriangle } from "lucide-react";

const TABS = ["Profile", "Notifications", "Security"] as const;
type Tab = (typeof TABS)[number];

const NOTIF_KEY = "tajir_notif_prefs";

interface NotifPrefs {
  daily: boolean;
  lowStock: boolean;
  overdue: boolean;
  newSale: boolean;
  whatsappNumber: string;
}

const DEFAULT_PREFS: NotifPrefs = {
  daily: true,
  lowStock: true,
  overdue: true,
  newSale: false,
  whatsappNumber: "",
};

export function TenantSettingsPage() {
  useEffect(() => {
    document.title = "Settings — Tajir";
  }, []);

  const [tab, setTab] = useState<Tab>("Profile");

  return (
    <div className="space-y-5">
      <div className="flex gap-1 border-b border-border overflow-x-auto">
        {TABS.map((t) => (
          <button
            key={t}
            onClick={() => setTab(t)}
            className={cn(
              "px-4 py-2 text-sm font-medium border-b-2 transition whitespace-nowrap",
              tab === t ? "border-brand text-brand" : "border-transparent text-muted-foreground hover:text-foreground",
            )}
          >
            {t}
          </button>
        ))}
      </div>

      {tab === "Profile" && <ProfileTab />}
      {tab === "Notifications" && <NotificationsTab />}
      {tab === "Security" && <SecurityTab />}
    </div>
  );
}

function ProfileTab() {
  const { data, isLoading, isError, refetch } = useProfile();

  if (isLoading) {
    return (
      <Card className="max-w-2xl space-y-4">
        <Skeleton className="h-20" />
        <Skeleton className="h-10" />
        <Skeleton className="h-10" />
      </Card>
    );
  }

  if (isError || !data) {
    return (
      <Card className="max-w-2xl text-center !p-8">
        <AlertTriangle className="size-8 mx-auto text-warning mb-2" />
        <p className="text-sm text-muted-foreground mb-3">Could not load your profile.</p>
        <Button onClick={() => refetch()} variant="secondary">Retry</Button>
      </Card>
    );
  }

  const fullName = `${data.first_name ?? ""} ${data.last_name ?? ""}`.trim() || data.username || data.email || "Owner";

  return (
    <Card className="max-w-2xl space-y-5">
      <div className="flex items-center gap-4">
        <Avatar name={fullName} size={64} className="!text-lg" />
        <div className="min-w-0">
          <h2 className="text-lg font-semibold truncate">{fullName}</h2>
          <p className="text-sm text-muted-foreground truncate">{data.role ?? "Tenant Admin"}</p>
          {data.tenant?.name && (
            <p className="text-xs text-muted-foreground truncate mt-0.5">Tenant: {data.tenant.name}</p>
          )}
        </div>
      </div>

      <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
        <Input label="First Name" defaultValue={data.first_name ?? ""} disabled leftIcon={<User2 className="size-4" />} />
        <Input label="Last Name" defaultValue={data.last_name ?? ""} disabled leftIcon={<User2 className="size-4" />} />
        <Input label="Email" type="email" defaultValue={data.email ?? ""} disabled leftIcon={<Mail className="size-4" />} />
        <Input label="Phone" defaultValue={data.phone_number ?? ""} disabled leftIcon={<Phone className="size-4" />} />
        <Input label="Username" defaultValue={data.username ?? ""} disabled />
        <Input label="Role" defaultValue={data.role ?? ""} disabled />
      </div>

      <p className="text-xs text-muted-foreground">
        Profile details are managed by your platform administrator. Contact support to change your name, email, or phone.
      </p>
    </Card>
  );
}

function NotificationsTab() {
  const [prefs, setPrefs] = useState<NotifPrefs>(DEFAULT_PREFS);
  const [saving, setSaving] = useState(false);

  useEffect(() => {
    if (typeof window === "undefined") return;
    const raw = localStorage.getItem(NOTIF_KEY);
    if (raw) {
      try { setPrefs({ ...DEFAULT_PREFS, ...JSON.parse(raw) }); } catch { /* ignore */ }
    } else {
      // Seed phone from auth profile
      const p = auth.profile;
      if (p?.phone) setPrefs((prev) => ({ ...prev, whatsappNumber: p.phone! }));
    }
  }, []);

  const update = <K extends keyof NotifPrefs>(key: K, value: NotifPrefs[K]) =>
    setPrefs((p) => ({ ...p, [key]: value }));

  const save = async () => {
    setSaving(true);
    await new Promise((r) => setTimeout(r, 300));
    localStorage.setItem(NOTIF_KEY, JSON.stringify(prefs));
    setSaving(false);
    toast.success("Notification preferences saved");
  };

  const Row = ({ k, title, desc }: { k: keyof NotifPrefs; title: string; desc: string }) => (
    <div className="flex items-center justify-between p-3 rounded-lg border border-border">
      <div>
        <div className="font-semibold text-sm">{title}</div>
        <div className="text-xs text-muted-foreground">{desc}</div>
      </div>
      <Toggle checked={!!prefs[k]} onChange={(v) => update(k, v as never)} />
    </div>
  );

  return (
    <Card className="max-w-2xl space-y-3">
      <h3 className="font-semibold">WhatsApp & Email alerts</h3>
      <Row k="daily" title="Daily Summary" desc="End-of-day sales summary on WhatsApp" />
      <Row k="lowStock" title="Low Stock Alerts" desc="Notify when inventory falls below threshold" />
      <Row k="overdue" title="Overdue Payment Reminders" desc="Daily reminders for overdue customers" />
      <Row k="newSale" title="New Sale Alerts" desc="Push a notification for every new sale" />

      <Input
        label="WhatsApp number for alerts"
        placeholder="+92 300 0000000"
        value={prefs.whatsappNumber}
        onChange={(e) => update("whatsappNumber", e.target.value)}
        leftIcon={<Phone className="size-4" />}
      />

      <div className="flex justify-end pt-2">
        <Button onClick={save} loading={saving}>Save preferences</Button>
      </div>
    </Card>
  );
}

function SecurityTab() {
  const navigate = useNavigate();
  const [loggingOut, setLoggingOut] = useState(false);
  const [confirmOpen, setConfirmOpen] = useState(false);

  const onLogout = async () => {
    setLoggingOut(true);
    await logoutRequest();
    auth.clear();
    setLoggingOut(false);
    toast.success("You have been signed out");
    navigate("/login", { replace: true });
  };

  return (
    <div className="max-w-2xl space-y-5">
      <Card className="space-y-4">
        <h3 className="font-semibold">Change Password</h3>
        <Input label="Current Password" type="password" placeholder="••••••••" />
        <Input label="New Password" type="password" placeholder="••••••••" />
        <Input label="Confirm New Password" type="password" placeholder="••••••••" />
        <div className="flex justify-end">
          <Button onClick={() => toast.info("Password change endpoint not available yet")}>Update Password</Button>
        </div>
      </Card>

      <Card className="space-y-3">
        <h3 className="font-semibold">Active Session</h3>
        <div className="flex justify-between items-center p-3 rounded-lg border border-border">
          <div>
            <div className="text-sm font-medium">This device</div>
            <div className="text-xs text-muted-foreground">Signed in as {auth.profile?.email ?? auth.profile?.username ?? "current user"}</div>
          </div>
          <span className="inline-flex items-center px-2 py-0.5 rounded-full bg-success/10 text-success text-xs font-medium">
            Current
          </span>
        </div>
      </Card>

      <Card className="border-danger/30 bg-danger-soft/30">
        <div className="flex items-start justify-between gap-4">
          <div>
            <h3 className="font-semibold text-danger flex items-center gap-2">
              <LogOut className="size-4" /> Sign out
            </h3>
            <p className="text-sm text-muted-foreground mt-1">
              You'll need to sign back in to access your dashboard. Your tokens will be revoked on the server.
            </p>
          </div>
          <Button variant="danger" onClick={() => setConfirmOpen(true)} leftIcon={<LogOut className="size-4" />}>
            Sign out
          </Button>
        </div>
      </Card>

      {confirmOpen && (
        <div className="fixed inset-0 z-50 grid place-items-center bg-black/40 p-4" role="dialog" aria-modal="true">
          <Card className="max-w-sm w-full !p-6 space-y-4">
            <div className="flex items-start gap-3">
              <div className="size-10 rounded-full bg-danger-soft text-danger grid place-items-center shrink-0">
                <LogOut className="size-5" />
              </div>
              <div>
                <h4 className="font-semibold">Sign out of Tajir?</h4>
                <p className="text-sm text-muted-foreground mt-1">
                  Your session will end on this device. You can sign in again anytime.
                </p>
              </div>
            </div>
            <div className="flex justify-end gap-2">
              <Button variant="ghost" onClick={() => setConfirmOpen(false)} disabled={loggingOut}>Cancel</Button>
              <Button variant="danger" onClick={onLogout} loading={loggingOut}>Sign out</Button>
            </div>
          </Card>
        </div>
      )}
    </div>
  );
}
