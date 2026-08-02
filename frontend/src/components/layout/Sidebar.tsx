import { NavLink } from "react-router-dom";
import {
  LayoutDashboard, Video, BarChart3, User, Shield, MessagesSquare, Sparkles,
} from "lucide-react";
import { cn } from "@/utils/cn";
import { useAuth } from "@/contexts/AuthContext";

const navItems = [
  { to: "/dashboard", label: "Dashboard", icon: LayoutDashboard },
  { to: "/meetings", label: "Meetings", icon: Video },
  { to: "/chat", label: "Chat", icon: MessagesSquare },
  { to: "/analytics", label: "Analytics", icon: BarChart3 },
  { to: "/profile", label: "Profile", icon: User },
];

export function Sidebar() {
  const { user } = useAuth();

  return (
    <aside className="hidden w-64 shrink-0 flex-col border-r border-white/10 bg-gray-950/60 p-4 lg:flex">
      <div className="mb-8 flex items-center gap-2 px-2">
        <div className="flex h-9 w-9 items-center justify-center rounded-xl bg-brand-600">
          <Sparkles className="h-5 w-5 text-white" />
        </div>
        <span className="text-lg font-semibold text-white">MeetingAI</span>
      </div>

      <nav className="flex flex-1 flex-col gap-1">
        {navItems.map(({ to, label, icon: Icon }) => (
          <NavLink
            key={to}
            to={to}
            className={({ isActive }) =>
              cn(
                "flex items-center gap-3 rounded-lg px-3 py-2.5 text-sm font-medium transition-colors",
                isActive ? "bg-brand-600/20 text-brand-400" : "text-gray-400 hover:bg-white/5 hover:text-gray-200"
              )
            }
          >
            <Icon className="h-4.5 w-4.5" />
            {label}
          </NavLink>
        ))}

        {user?.role === "admin" && (
          <NavLink
            to="/admin"
            className={({ isActive }) =>
              cn(
                "flex items-center gap-3 rounded-lg px-3 py-2.5 text-sm font-medium transition-colors",
                isActive ? "bg-brand-600/20 text-brand-400" : "text-gray-400 hover:bg-white/5 hover:text-gray-200"
              )
            }
          >
            <Shield className="h-4.5 w-4.5" />
            Admin
          </NavLink>
        )}
      </nav>

      {user && (
        <div className="mt-auto rounded-xl bg-white/5 p-3">
          <p className="text-xs text-gray-500">AI Credits</p>
          <p className="text-lg font-semibold text-brand-400">{user.ai_credits}</p>
        </div>
      )}
    </aside>
  );
}
