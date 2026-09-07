import { useState, type FormEvent } from "react";
import { useNavigate, useLocation } from "react-router-dom";
import { Card } from "@/components/ui-tajir/Card";
import { Input } from "@/components/ui-tajir/Input";
import { Button } from "@/components/ui-tajir/Button";
import { auth, type UserRole } from "@/lib/auth";
import { Eye, EyeOff, Lock, Mail } from "lucide-react"; // Note: You can swap Mail for User if preferred
import { api } from "@/api/axios";
import { loginRequest, backendRoleToAppRole, type Profile } from "@/api/services";

export default function LoginPage() {
  const navigate = useNavigate();
  const location = useLocation() as { state?: { from?: string } };

  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [show, setShow] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [loading, setLoading] = useState(false);

  const onSubmit = async (e: FormEvent) => {
    e.preventDefault();
    setError(null);

    if (!email || !password) {
      setError("Email and password are required.");
      return;
    }
    setLoading(true);
    let role: UserRole = "worker";
    let profile: Profile | undefined;

    try {
      const res = await loginRequest(email, password);

      localStorage.setItem("access_token", res.access);
      localStorage.setItem("refresh_token", res.refresh);

      profile = res.user;
      if (!profile) {
        const { data } = await api.get<Profile>("/profile/");
        profile = data;
      }
      role = backendRoleToAppRole(profile?.role);
      auth.setSession({
        access: res.access,
        refresh: res.refresh,
        role,
        profile: {
          id: profile?.id,
          email: profile?.email,
          username: profile?.username,
          firstName: profile?.first_name,
          lastName: profile?.last_name,
          phone: profile?.phone_number,
        },
      });
    } catch (err: unknown) {
      auth.clear();
      const msg = err as {
        response?: { data?: { detail?: string; message?: string } };
        message?: string;
      };
      setError(
        msg?.response?.data?.detail ??
          msg?.response?.data?.message ??
          "Invalid credentials. Please try again.",
      );
      setLoading(false);
      return;
    }
    setLoading(false);
    const dest =
      location.state?.from && location.state.from !== "/login"
        ? location.state.from
        : auth.homeFor(role);
    navigate(dest, { replace: true });
  };

  return (
    <div className="min-h-screen bg-background flex items-center justify-center px-4 py-10">
      <div className="w-full max-w-md">
        <div className="text-center mb-6">
          <div className="text-[28px] font-bold text-brand tracking-tight leading-none">Tajir</div>
          <p className="mt-1.5 text-sm text-muted-foreground">Wholesale Management Platform</p>
        </div>

        <Card className="!p-7">
          <h1 className="text-xl font-semibold mb-1">Sign in</h1>
          <p className="text-sm text-muted-foreground mb-5">
            Enter your credentials to access your dashboard.
          </p>

          {error && (
            <div className="mb-4 rounded-lg bg-danger-soft border border-danger/30 text-danger px-3 py-2 text-sm">
              {error}
            </div>
          )}

          <form onSubmit={onSubmit} className="space-y-4">
            <Input
              label="Email"
              type="text"
              autoComplete="email"
              placeholder="you@business.pk"
              value={email}
              onChange={(e) => setEmail(e.target.value)}
              leftIcon={<Mail className="size-4" />}
            />
            <Input
              label="Password"
              type={show ? "text" : "password"}
              autoComplete="current-password"
              placeholder="••••••••"
              value={password}
              onChange={(e) => setPassword(e.target.value)}
              leftIcon={<Lock className="size-4" />}
              rightIcon={
                <button
                  type="button"
                  onClick={() => setShow((s) => !s)}
                  className="hover:text-foreground"
                  aria-label={show ? "Hide password" : "Show password"}
                >
                  {show ? <EyeOff className="size-4" /> : <Eye className="size-4" />}
                </button>
              }
            />

            <div className="flex justify-end">
              <button
                type="button"
                onClick={() => navigate("/forgot-password")}
                className="text-sm text-brand hover:underline"
              >
                Forgot password?
              </button>
            </div>

            <Button type="submit" fullWidth loading={loading}>
              Sign in
            </Button>
          </form>

          <p className="mt-5 text-center text-xs text-muted-foreground">
            Connected to{" "}
            <span className="font-medium text-foreground">
              {import.meta.env.VITE_API_URL || "/api"}
            </span>
          </p>
        </Card>
      </div>
    </div>
  );
}
