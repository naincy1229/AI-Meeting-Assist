import { useState } from "react";
import { useMutation, useQueryClient } from "@tanstack/react-query";
import { api } from "@/services/api";
import { useAuth } from "@/contexts/AuthContext";
import { Card } from "@/components/ui/Card";
import { Input } from "@/components/ui/Input";
import { Button } from "@/components/ui/Button";
import { getApiErrorMessage } from "@/services/api";

export default function Profile() {
  const { user, refreshUser } = useAuth();
  const queryClient = useQueryClient();
  const [fullName, setFullName] = useState(user?.full_name || "");
  const [theme, setTheme] = useState(user?.theme || "dark");
  const [timezone, setTimezone] = useState(user?.timezone || "UTC");
  const [currentPassword, setCurrentPassword] = useState("");
  const [newPassword, setNewPassword] = useState("");
  const [message, setMessage] = useState("");
  const [error, setError] = useState("");

  const profileMutation = useMutation({
    mutationFn: () => api.patch("/users/me", { full_name: fullName, theme, timezone }),
    onSuccess: async () => { await refreshUser(); setMessage("Profile updated"); },
    onError: (err) => setError(getApiErrorMessage(err)),
  });

  const passwordMutation = useMutation({
    mutationFn: () => api.post("/auth/change-password", { current_password: currentPassword, new_password: newPassword }),
    onSuccess: () => { setMessage("Password changed"); setCurrentPassword(""); setNewPassword(""); },
    onError: (err) => setError(getApiErrorMessage(err)),
  });

  return (
    <div className="max-w-2xl space-y-6 animate-fade-in">
      <h1 className="text-2xl font-bold text-white">Profile & Settings</h1>
      {message && <p className="rounded-lg bg-emerald-500/10 px-3 py-2 text-sm text-emerald-400">{message}</p>}
      {error && <p className="rounded-lg bg-red-500/10 px-3 py-2 text-sm text-red-400">{error}</p>}

      <Card className="space-y-4 p-6">
        <h2 className="font-semibold text-white">Account Details</h2>
        <Input label="Full name" value={fullName} onChange={(e) => setFullName(e.target.value)} />
        <Input label="Email" value={user?.email} disabled />
        <div className="grid grid-cols-2 gap-4">
          <div>
            <label className="mb-1.5 block text-sm font-medium text-gray-300">Theme</label>
            <select value={theme} onChange={(e) => setTheme(e.target.value)} className="input-field">
              <option value="dark">Dark</option>
              <option value="light">Light</option>
            </select>
          </div>
          <Input label="Timezone" value={timezone} onChange={(e) => setTimezone(e.target.value)} />
        </div>
        <Button onClick={() => profileMutation.mutate()} isLoading={profileMutation.isPending}>Save changes</Button>
      </Card>

      <Card className="space-y-4 p-6">
        <h2 className="font-semibold text-white">Change Password</h2>
        <Input label="Current password" type="password" value={currentPassword} onChange={(e) => setCurrentPassword(e.target.value)} />
        <Input label="New password" type="password" value={newPassword} onChange={(e) => setNewPassword(e.target.value)} />
        <Button onClick={() => passwordMutation.mutate()} isLoading={passwordMutation.isPending}>Update password</Button>
      </Card>

      <Card className="p-6">
        <h2 className="font-semibold text-white">API Keys</h2>
        <p className="mt-1 text-sm text-gray-500">Manage integrations and API access for your account.</p>
        <div className="mt-4 rounded-lg bg-white/5 p-3 font-mono text-xs text-gray-400">
          sk-•••••••••••••••••••••••••••••••
        </div>
      </Card>
    </div>
  );
}
