import { cn } from "@/lib/utils";
import { Avatar } from "@/components/ui-tajir/Avatar";
import { Bell, LogOut } from "lucide-react";
import { Link, NavLink, useNavigate } from "react-router-dom";
import { auth } from "@/lib/auth";
import { logoutRequest } from "@/api/services";
import type { ComponentType, ReactNode } from "react";

export interface SidebarItem {
  label: string;
  icon: ComponentType<{ className?: string }>;
  path: string;
  end?: boolean;
}

interface Props {
  brand: { title: string; subtitle?: string };
  sidebarItems: SidebarItem[];
  topBarTitle: ReactNode;
  topBarRight?: ReactNode;
  userName: string;
  userRole: string;
  children: ReactNode;
}

export function AppLayout({
  brand,
  sidebarItems,
  topBarTitle,
  topBarRight,
  userName,
  userRole,
  children,
}: Props) {
  const navigate = useNavigate();
  const logout = async () => {
    await logoutRequest();
    auth.clear();
    navigate("/login", { replace: true });
  };

  return (
    <div className="min-h-screen bg-background">
      {/* Sidebar - desktop */}
      <aside className="hidden md:flex fixed left-0 top-0 h-full w-60 bg-sidebar text-sidebar-foreground flex-col z-30">
        <div className="px-5 pt-6 pb-5 border-b border-white/10">
          <Link to="/" className="block">
            <div className="text-[22px] font-bold leading-none">{brand.title}</div>
            {brand.subtitle && (
              <div className="mt-1 text-[11px] font-medium tracking-wide text-sidebar-muted">
                {brand.subtitle}
              </div>
            )}
          </Link>
        </div>

        <nav className="flex-1 px-3 py-4 space-y-1 overflow-y-auto">
          {sidebarItems.map((item) => {
            const Icon = item.icon;
            return (
              <NavLink
                key={item.path}
                to={item.path}
                end={item.end}
                className={({ isActive }) =>
                  cn(
                    "flex items-center gap-3 px-3 py-2 rounded-lg text-sm transition-colors",
                    isActive
                      ? "bg-sidebar-active text-white font-medium"
                      : "text-[#9FE1CB] hover:bg-[rgba(6,95,70,0.4)] hover:text-white",
                  )
                }
              >
                <Icon className="size-[18px]" />
                <span>{item.label}</span>
              </NavLink>
            );
          })}
        </nav>

        <div className="px-3 py-4 border-t border-white/10">
          <div className="flex items-center gap-3 px-2 py-2">
            <Avatar name={userName} size={36} />
            <div className="flex-1 min-w-0">
              <div className="text-sm font-medium truncate">{userName}</div>
              <div className="text-[11px] text-sidebar-muted truncate">{userRole}</div>
            </div>
            <button
              onClick={logout}
              className="p-2 rounded-md text-[#9FE1CB] hover:bg-[rgba(6,95,70,0.4)] hover:text-white"
              aria-label="Sign out"
              title="Sign out"
            >
              <LogOut className="size-4" />
            </button>
          </div>
        </div>
      </aside>

      {/* Main */}
      <div className="md:ml-60 flex flex-col min-h-screen">
        <header className="h-16 bg-surface border-b border-border flex items-center justify-between px-6 sticky top-0 z-20">
          <div className="text-lg font-semibold text-foreground truncate">{topBarTitle}</div>
          <div className="flex items-center gap-3">
            {topBarRight}
            <button className="relative p-2 rounded-lg hover:bg-muted text-muted-foreground" aria-label="Notifications">
              <Bell className="size-5" />
              <span className="absolute top-1.5 right-1.5 size-2 bg-danger rounded-full" />
            </button>
            <Avatar name={userName} size={36} />
          </div>
        </header>

        <main className="flex-1 p-6 md:p-8 pb-24 md:pb-8">{children}</main>
      </div>

      {/* Mobile bottom nav */}
      <nav className="md:hidden fixed bottom-0 inset-x-0 z-30 bg-sidebar border-t border-white/10 flex items-stretch justify-around px-2 py-1.5">
        {sidebarItems.slice(0, 5).map((item) => {
          const Icon = item.icon;
          return (
            <NavLink
              key={item.path}
              to={item.path}
              end={item.end}
              className={({ isActive }) =>
                cn(
                  "flex flex-col items-center gap-0.5 flex-1 py-1.5 rounded-md text-[10px]",
                  isActive ? "text-white" : "text-[#9FE1CB]",
                )
              }
            >
              <Icon className="size-5" />
              <span className="truncate max-w-[60px]">{item.label}</span>
            </NavLink>
          );
        })}
      </nav>
    </div>
  );
}
