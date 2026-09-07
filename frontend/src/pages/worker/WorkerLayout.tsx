import { NavLink, Outlet, useLocation, useNavigate } from "react-router-dom";
import { Receipt, List, PackagePlus, LogOut } from "lucide-react";
import { Avatar } from "@/components/ui-tajir/Avatar";
import { auth } from "@/lib/auth";
import { cn } from "@/lib/utils";
import { useMemo } from "react";

const items = [
  { path: "/app/billing", label: "Billing", icon: Receipt },
  { path: "/app/bills", label: "My Bills", icon: List },
  { path: "/app/stock-in", label: "Stock In", icon: PackagePlus },
];

const titles: Record<string, string> = {
  "/app/billing": "New Bill",
  "/app/bills": "My Bills Today",
  "/app/stock-in": "Stock In",
};

export function WorkerLayout() {
  const { pathname } = useLocation();
  const navigate = useNavigate();
  const title = useMemo(() => titles[pathname] ?? "Tajir", [pathname]);

  const logout = () => {
    auth.clear();
    navigate("/login", { replace: true });
  };

  return (
    <div className="min-h-screen bg-background">
      <header className="h-14 bg-surface border-b border-border flex items-center justify-between px-4 sticky top-0 z-30">
        <div className="w-9" />
        <div className="font-bold text-base">{title}</div>
        <button onClick={logout} className="p-1.5 rounded-full hover:bg-muted" aria-label="Logout">
          <LogOut className="size-5 text-muted-foreground" />
        </button>
      </header>

      <main className="p-4 pb-24 max-w-md mx-auto">
        <Outlet />
      </main>

      <nav className="fixed bottom-0 inset-x-0 z-30 bg-surface border-t border-border h-14 shadow-[0_-2px_8px_rgba(0,0,0,0.04)] flex">
        {items.map((it) => {
          const Icon = it.icon;
          return (
            <NavLink
              key={it.path}
              to={it.path}
              className={({ isActive }) =>
                cn(
                  "flex-1 flex flex-col items-center justify-center text-[10px] font-medium gap-0.5 transition-colors",
                  isActive ? "text-brand" : "text-muted-foreground",
                )
              }
            >
              <Icon className="size-5" />
              {it.label}
            </NavLink>
          );
        })}
      </nav>
    </div>
  );
}
