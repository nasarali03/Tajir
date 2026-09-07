export type UserRole = "super_admin" | "owner" | "manager" | "worker";

export interface StoredProfile {
  id?: string | number;
  email?: string;
  username?: string;
  firstName?: string;
  lastName?: string;
  phone?: string;
}

export const auth = {
  get token() {
    if (typeof window === "undefined") return null;
    return localStorage.getItem("access_token");
  },
  get role(): UserRole | null {
    if (typeof window === "undefined") return null;
    return localStorage.getItem("user_role") as UserRole | null;
  },
  get profile(): StoredProfile | null {
    if (typeof window === "undefined") return null;
    const raw = localStorage.getItem("user_profile");
    if (!raw) return null;
    try {
      return JSON.parse(raw) as StoredProfile;
    } catch {
      return null;
    }
  },
  isAuthed() {
    return !!this.token;
  },
  setSession(opts: { access: string; refresh: string; role: UserRole; profile?: StoredProfile }) {
    localStorage.setItem("access_token", opts.access);
    localStorage.setItem("refresh_token", opts.refresh);
    localStorage.setItem("user_role", opts.role);
    if (opts.profile) localStorage.setItem("user_profile", JSON.stringify(opts.profile));
  },
  setProfile(profile: StoredProfile) {
    localStorage.setItem("user_profile", JSON.stringify(profile));
  },
  clear() {
    localStorage.removeItem("access_token");
    localStorage.removeItem("refresh_token");
    localStorage.removeItem("user_role");
    localStorage.removeItem("user_profile");
  },
  homeFor(role: UserRole | null): string {
    switch (role) {
      case "super_admin":
        return "/super-admin";
      case "owner":
        return "/dashboard";
      case "manager":
      case "worker":
        return "/app";
      default:
        return "/login";
    }
  },
};
