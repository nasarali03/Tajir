import { useState } from "react";
import { useNavigate } from "react-router-dom";
import { useForm } from "react-hook-form";
import { zodResolver } from "@hookform/resolvers/zod";
import { z } from "zod";
import { Card } from "@/components/ui-tajir/Card";
import { Input } from "@/components/ui-tajir/Input";
import { Button } from "@/components/ui-tajir/Button";
import { useCreateTenant } from "@/api/services";
import { CheckCircle2, Eye, EyeOff, AlertCircle } from "lucide-react";
import { cn } from "@/lib/utils";

function slugify(s: string) {
  return s.trim().toLowerCase().replace(/[^a-z0-9]+/g, "-").replace(/^-+|-+$/g, "");
}

const schema = z
  .object({
    tenant_name: z.string().min(2, "Required"),
    tenant_slug: z.string().min(2, "Required").regex(/^[a-z0-9-]+$/, "Lowercase letters, numbers, dashes"),
    tenant_description: z.string().optional(),
    admin_email: z.string().email("Invalid email"),
    admin_first_name: z.string().min(1, "Required"),
    admin_last_name: z.string().min(1, "Required"),
    admin_phone_number: z.string().min(7, "Phone required"),
    admin_password: z.string().min(8, "Min 8 characters"),
    confirm: z.string(),
  })
  .refine((d) => d.admin_password === d.confirm, {
    message: "Passwords do not match",
    path: ["confirm"],
  });

type FormVals = z.infer<typeof schema>;

function strength(pw: string): { score: number; label: string; color: string } {
  let s = 0;
  if (pw.length >= 8) s++;
  if (/[A-Z]/.test(pw)) s++;
  if (/[0-9]/.test(pw)) s++;
  if (/[^A-Za-z0-9]/.test(pw)) s++;
  if (s <= 1) return { score: 1, label: "Weak", color: "bg-danger" };
  if (s === 2 || s === 3) return { score: 2, label: "Medium", color: "bg-warning" };
  return { score: 3, label: "Strong", color: "bg-success" };
}

export function CreateTenantPage() {
  const navigate = useNavigate();
  const [showPw, setShowPw] = useState(false);
  const [showCp, setShowCp] = useState(false);
  const [success, setSuccess] = useState<FormVals | null>(null);
  const [serverErr, setServerErr] = useState<string | null>(null);
  const create = useCreateTenant();

  const form = useForm<FormVals>({ resolver: zodResolver(schema) });
  const pw = form.watch("admin_password") ?? "";
  const stats = strength(pw);
  const tenantName = form.watch("tenant_name") ?? "";

  // Auto-fill slug as user types business name
  const onNameBlur = () => {
    const current = form.getValues("tenant_slug");
    if (!current && tenantName) form.setValue("tenant_slug", slugify(tenantName));
  };

  const onSubmit = (vals: FormVals) => {
    setServerErr(null);
    create.mutate(
      {
        tenant_name: vals.tenant_name,
        tenant_slug: vals.tenant_slug,
        tenant_description: vals.tenant_description,
        admin_email: vals.admin_email,
        admin_first_name: vals.admin_first_name,
        admin_last_name: vals.admin_last_name,
        admin_password: vals.admin_password,
        admin_phone_number: vals.admin_phone_number,
        permission_codes: ["can_create_users", "can_view_reports"],
      },
      {
        onSuccess: () => setSuccess(vals),
        onError: (err: unknown) => {
          const e = err as { response?: { data?: Record<string, unknown> } };
          const data = e?.response?.data;
          const firstMsg =
            (typeof data === "object" && data && Object.values(data).flat().filter((v) => typeof v === "string")[0]) ||
            "Could not create tenant. Please try again.";
          setServerErr(String(firstMsg));
        },
      },
    );
  };

  if (success) {
    return (
      <div className="max-w-xl mx-auto">
        <Card className="text-center !p-10">
          <div className="mx-auto size-16 rounded-full bg-brand-soft text-brand grid place-items-center mb-4">
            <CheckCircle2 className="size-9" />
          </div>
          <h2 className="text-2xl font-semibold">Tenant Created Successfully!</h2>
          <p className="mt-1 text-muted-foreground">The new tenant and admin login are ready.</p>
          <div className="mt-5 rounded-lg border border-border p-4 text-left text-sm space-y-1.5 bg-[#F9FAFB]">
            <div className="flex justify-between"><span className="text-muted-foreground">Business</span><span className="font-medium">{success.tenant_name}</span></div>
            <div className="flex justify-between"><span className="text-muted-foreground">Slug</span><span className="font-medium">{success.tenant_slug}</span></div>
            <div className="flex justify-between"><span className="text-muted-foreground">Admin</span><span className="font-medium">{success.admin_email}</span></div>
          </div>
          <div className="mt-6 flex gap-3 justify-center">
            <Button onClick={() => navigate("/super-admin/tenants")}>View Tenants</Button>
            <Button variant="secondary" onClick={() => { setSuccess(null); form.reset(); }}>Create Another</Button>
          </div>
        </Card>
      </div>
    );
  }

  return (
    <div className="max-w-2xl mx-auto">
      <Card className="!p-7">
        <h2 className="text-xl font-semibold">Create New Tenant</h2>
        <p className="text-sm text-muted-foreground">Sets up a business account and their admin login.</p>

        {serverErr && (
          <div className="mt-4 rounded-lg bg-danger-soft border border-danger/30 text-danger px-3 py-2 text-sm flex items-start gap-2">
            <AlertCircle className="size-4 mt-0.5" />
            {serverErr}
          </div>
        )}

        <form onSubmit={form.handleSubmit(onSubmit)} className="mt-6 space-y-7">
          <section className="border-l-4 border-brand pl-4">
            <h3 className="font-semibold text-foreground">Business Information</h3>
            <div className="mt-4 space-y-4">
              <Input
                label="Business Name"
                placeholder="e.g. Ahmed Wholesale Traders"
                error={form.formState.errors.tenant_name?.message}
                {...form.register("tenant_name", { onBlur: onNameBlur })}
              />
              <Input
                label="Slug"
                placeholder="ahmed-wholesale"
                error={form.formState.errors.tenant_slug?.message}
                {...form.register("tenant_slug")}
              />
              <div>
                <label className="block text-sm font-medium mb-1.5">Description</label>
                <textarea
                  rows={2}
                  placeholder="Short description (optional)"
                  className="w-full rounded-lg border border-input bg-surface text-sm p-3 focus:outline-none focus:ring-2 focus:ring-ring focus:border-ring"
                  {...form.register("tenant_description")}
                />
              </div>
            </div>
          </section>

          <section className="border-l-4 border-accent-purple pl-4">
            <h3 className="font-semibold text-foreground">Tenant Admin Account</h3>
            <div className="mt-4 grid grid-cols-1 sm:grid-cols-2 gap-4">
              <Input label="First Name" placeholder="Ahmed" error={form.formState.errors.admin_first_name?.message} {...form.register("admin_first_name")} />
              <Input label="Last Name" placeholder="Raza" error={form.formState.errors.admin_last_name?.message} {...form.register("admin_last_name")} />
            </div>
            <div className="mt-4 space-y-4">
              <Input
                label="Email"
                type="email"
                placeholder="admin@business.pk"
                error={form.formState.errors.admin_email?.message}
                {...form.register("admin_email")}
              />
              <Input label="Phone Number" placeholder="+923001234567" error={form.formState.errors.admin_phone_number?.message} {...form.register("admin_phone_number")} />
              <div>
                <Input
                  label="Password"
                  type={showPw ? "text" : "password"}
                  error={form.formState.errors.admin_password?.message}
                  rightIcon={
                    <button type="button" onClick={() => setShowPw((s) => !s)} className="hover:text-foreground" aria-label="Toggle password">
                      {showPw ? <EyeOff className="size-4" /> : <Eye className="size-4" />}
                    </button>
                  }
                  {...form.register("admin_password")}
                />
                {pw && (
                  <div className="mt-2">
                    <div className="h-1.5 w-full bg-muted rounded-full overflow-hidden">
                      <div className={cn("h-full transition-all", stats.color)} style={{ width: `${(stats.score / 3) * 100}%` }} />
                    </div>
                    <p className="mt-1 text-xs text-muted-foreground">Strength: <span className="font-medium text-foreground">{stats.label}</span></p>
                  </div>
                )}
              </div>
              <Input
                label="Confirm Password"
                type={showCp ? "text" : "password"}
                error={form.formState.errors.confirm?.message}
                rightIcon={
                  <button type="button" onClick={() => setShowCp((s) => !s)} className="hover:text-foreground" aria-label="Toggle password">
                    {showCp ? <EyeOff className="size-4" /> : <Eye className="size-4" />}
                  </button>
                }
                {...form.register("confirm")}
              />
            </div>
          </section>

          <div className="flex items-center justify-between pt-2 border-t border-border">
            <Button type="button" variant="ghost" onClick={() => navigate("/super-admin/tenants")}>Cancel</Button>
            <Button type="submit" loading={create.isPending}>Create Tenant &amp; Admin</Button>
          </div>
        </form>
      </Card>
    </div>
  );
}
