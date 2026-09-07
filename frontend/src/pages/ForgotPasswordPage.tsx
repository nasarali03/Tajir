import { useState, type FormEvent } from "react";
import { useNavigate } from "react-router-dom";
import { Card } from "@/components/ui-tajir/Card";
import { Input } from "@/components/ui-tajir/Input";
import { Button } from "@/components/ui-tajir/Button";
import { Mail, ArrowLeft } from "lucide-react";
import { api } from "@/api/axios";

export default function ForgotPasswordPage() {
  const navigate = useNavigate();
  const [email, setEmail] = useState("");
  const [error, setError] = useState<string | null>(null);
  const [success, setSuccess] = useState(false);
  const [loading, setLoading] = useState(false);

  const onSubmit = async (e: FormEvent) => {
    e.preventDefault();
    setError(null);
    setSuccess(false);

    if (!email) {
      setError("Email is required.");
      return;
    }

    setLoading(true);

    try {
      const response = await api.post("/accounts/forgot-password/", { email });
      
      // Store token in session storage for the reset page
      if (response.data.token) {
        sessionStorage.setItem("resetToken", response.data.token);
      }
      
      setSuccess(true);
      setEmail("");
      
      // Redirect to reset password page after 2 seconds
      setTimeout(() => {
        navigate("/reset-password");
      }, 2000);
    } catch (err: unknown) {
      const msg = err as {
        response?: { data?: { detail?: string; message?: string } };
        message?: string;
      };
      setError(
        msg?.response?.data?.detail ??
          msg?.response?.data?.message ??
          "Failed to process forgot password request. Please try again.",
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
          <h1 className="text-xl font-semibold mb-1">Forgot Password?</h1>
          <p className="text-sm text-muted-foreground mb-5">
            Enter your email address and we'll send you a link to reset your password.
          </p>

          {success && (
            <div className="mb-4 rounded-lg bg-success-soft border border-success/30 text-success px-3 py-2 text-sm">
              Email sent successfully! Redirecting to reset password page...
            </div>
          )}

          {error && (
            <div className="mb-4 rounded-lg bg-danger-soft border border-danger/30 text-danger px-3 py-2 text-sm">
              {error}
            </div>
          )}

          <form onSubmit={onSubmit} className="space-y-4">
            <Input
              label="Email Address"
              type="email"
              autoComplete="email"
              placeholder="you@business.pk"
              value={email}
              onChange={(e) => setEmail(e.target.value)}
              leftIcon={<Mail className="size-4" />}
              disabled={loading || success}
            />

            <Button type="submit" fullWidth loading={loading} disabled={success}>
              Send Reset Link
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
