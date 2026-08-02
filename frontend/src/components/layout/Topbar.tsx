import { useState } from "react";
import { Bell, LogOut, Search } from "lucide-react";
import { useNavigate } from "react-router-dom";
import { useAuth } from "@/contexts/AuthContext";

export function Topbar() {
  const { user, logout } = useAuth();
  const navigate = useNavigate();
  const [query, setQuery] = useState("");

  const handleSearch = (e: React.FormEvent) => {
    e.preventDefault();
    if (query.trim()) navigate(`/meetings?keyword=${encodeURIComponent(query)}`);
  };

  return (
    <header className="flex h-16 items-center justify-between border-b border-white/10 bg-gray-950/60 px-6">
      <form onSubmit={handleSearch} className="relative w-full max-w-md">
        <Search className="absolute left-3 top-1/2 h-4 w-4 -translate-y-1/2 text-gray-500" />
        <input
          value={query}
          onChange={(e) => setQuery(e.target.value)}
          placeholder="Search meetings, tags, decisions..."
          className="input-field pl-9"
        />
      </form>

      <div className="flex items-center gap-4">
        <button
          onClick={() => navigate("/notifications")}
          className="relative rounded-lg p-2 text-gray-400 hover:bg-white/5 hover:text-gray-200"
        >
          <Bell className="h-5 w-5" />
        </button>

        <div className="flex items-center gap-3">
          <div className="flex h-9 w-9 items-center justify-center rounded-full bg-brand-600/20 text-sm font-semibold text-brand-400">
            {user?.full_name?.[0]?.toUpperCase() || "U"}
          </div>
          <div className="hidden sm:block">
            <p className="text-sm font-medium text-gray-100">{user?.full_name}</p>
            <p className="text-xs text-gray-500">{user?.email}</p>
          </div>
        </div>

        <button onClick={logout} className="rounded-lg p-2 text-gray-400 hover:bg-white/5 hover:text-red-400" title="Log out">
          <LogOut className="h-5 w-5" />
        </button>
      </div>
    </header>
  );
}
