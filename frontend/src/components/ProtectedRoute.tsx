import { Navigate, useLocation } from "react-router-dom";
import type { ReactNode } from "react";
import { auth, type UserRole } from "@/lib/auth";

export function ProtectedRoute({
  children,
  allow,
}: {
  children: ReactNode;
  allow?: UserRole[];
}) {
  const location = useLocation();
  if (!auth.isAuthed()) {
    return <Navigate to="/login" replace state={{ from: location.pathname }} />;
  }
  if (allow && auth.role && !allow.includes(auth.role)) {
    return <Navigate to={auth.homeFor(auth.role)} replace />;
  }
  return <>{children}</>;
}
