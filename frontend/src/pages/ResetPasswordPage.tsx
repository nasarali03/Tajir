import { useState, type FormEvent } from "react";
import { useNavigate, useSearchParams } from "react-router-dom";
import { Card } from "@/components/ui-tajir/Card";
import { Input } from "@/components/ui-tajir/Input";
import { Button } from "@/components/ui-tajir/Button";
import { Lock, Eye, EyeOff, ArrowLeft } from "lucide-react";
import { api } from "@/api/axios";

export default function ResetPasswordPage() {
  const navigate = useNavigate();
  const [searchParams] = useSearchParams();
  const tokenFromUrl = searchParams.get("token");
  const tokenFromSession = sessionStorage.getItem("resetToken");
  const token = tokenFromUrl || tokenFromSession;

  const [password, setPassword] = useState("");
  const [confirmPassword, setConfirmPassword] = useState("");
  const [showPassword, setShowPassword] = useState(false);
  const [showConfirmPassword, setShowConfirmPassword] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [success, setSuccess] = useState(false);
  const [loading, setLoading] = useState(false);

  // Validate token exists
  if (!token) {
    return (
      <div className="min-h-screen bg-background flex items-center justify-center px-4 py-10">
        <div className="w-full max-w-md">
          <div className="text-center mb-6">
            <div className="text-[28px] font-bold text-brand tracking-tight leading-none">Tajir</div>
            <p className="mt-1.5 text-sm text-muted-foreground">Wholesale Management Platform</p>
          </div>

          <Card className="!p-7">
            <div className="text-center">
              <h1 className="text-xl font-semibold mb-2">Invalid Reset Link</h1>
              <p className="text-sm text-muted-foreground mb-5">
                The password reset link is missing or invalid. Please request a new one.
              </p>

              <Button
                onClick={() => navigate("/forgot-password")}
                variant="secondary"
                fullWidth
              >
                Request New Link
              </Button>

              <button
                type="button"
                onClick={() => navigate("/login")}
                className="w-full mt-3 flex items-center justify-center gap-2 text-sm text-brand hover:underline"
              >
                <ArrowLeft className="size-4" />
                Back to Sign in
              </button>
            </div>
          </Card>
        </div>
      </div>
    );
  }

  const onSubmit = async (e: FormEvent) => {
    e.preventDefault();
    setError(null);
    setSuccess(false);

    if (!password || !confirmPassword) {
      setError("Both password fields are required.");
      return;
    }

    if (password.length < 6) {
      setError("Password must be at least 6 characters long.");
      return;
    }

    if (password !== confirmPassword) {
      setError("Passwords do not match.");
      return;
    }

    setLoading(true);

    try {
      await api.post("/accounts/reset-password/", {
        token,
        password,
        confirm_password: confirmPassword,
      });

      setSuccess(true);
      setPassword("");
      setConfirmPassword("");
      sessionStorage.removeItem("resetToken");

      // Redirect to login after 2 seconds
      setTimeout(() => {
        navigate("/login", { replace: true });
      }, 2000);
    } catch (err: unknown) {
      const msg = err as {
        response?: { data?: { detail?: string; message?: string } };
        message?: string;
      };
      setError(
        msg?.response?.data?.detail ??
          msg?.response?.data?.message ??
          "Failed to reset password. Please try again.",
      );
      setLoading(false);
    }
  };

  return (
    <div className="min-h-screen bg-background flex items-center justify-center px-4 py-10">
      <div className="w-full max-w-md">
        <div className="text-center mb-6">
          <div className="text-[28px] font-bold text-brand tracking-tight leading-none">Tajir</div>
          <p className="mt-1.5 text-sm text-muted-foreground">Wholesale Management Platform</p>
        </div>

        <Card className="!p-7">
          <h1 className="text-xl font-semibold mb-1">Reset Password</h1>
          <p className="text-sm text-muted-foreground mb-5">
            Enter your new password below to reset your account.
          </p>

          {success && (
            <div className="mb-4 rounded-lg bg-success-soft border border-success/30 text-success px-3 py-2 text-sm">
              Password reset successfully! Redirecting to login...
            </div>
          )}

          {error && (
            <div className="mb-4 rounded-lg bg-danger-soft border border-danger/30 text-danger px-3 py-2 text-sm">
              {error}
            </div>
          )}

          <form onSubmit={onSubmit} className="space-y-4">
            <Input
              label="New Password"
              type={showPassword ? "text" : "password"}
              autoComplete="new-password"
              placeholder="••••••••"
              value={password}
              onChange={(e) => setPassword(e.target.value)}
              leftIcon={<Lock className="size-4" />}
              rightIcon={
                <button
                  type="button"
                  onClick={() => setShowPassword((s) => !s)}
                  className="hover:text-foreground"
                  aria-label={showPassword ? "Hide password" : "Show password"}
                  tabIndex={-1}
                >
                  {showPassword ? <EyeOff className="size-4" /> : <Eye className="size-4" />}
                </button>
              }
              disabled={loading || success}
            />

            <Input
              label="Confirm Password"
              type={showConfirmPassword ? "text" : "password"}
              autoComplete="new-password"
              placeholder="••••••••"
              value={confirmPassword}
              onChange={(e) => setConfirmPassword(e.target.value)}
              leftIcon={<Lock className="size-4" />}
              rightIcon={
                <button
                  type="button"
                  onClick={() => setShowConfirmPassword((s) => !s)}
                  className="hover:text-foreground"
                  aria-label={showConfirmPassword ? "Hide password" : "Show password"}
                  tabIndex={-1}
                >
                  {showConfirmPassword ? <EyeOff className="size-4" /> : <Eye className="size-4" />}
                </button>
              }
              disabled={loading || success}
            />

            <Button type="submit" fullWidth loading={loading} disabled={success}>
              Reset Password
            </Button>
          </form>

          <div className="mt-5">
            <button
              type="button"
              onClick={() => navigate("/login")}
              className="w-full flex items-center justify-center gap-2 text-sm text-brand hover:underline"
            >
              <ArrowLeft className="size-4" />
              Back to Sign in
            </button>
          </div>
        </Card>
      </div>
    </div>
  );
}
