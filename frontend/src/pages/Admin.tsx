import { useQuery } from "@tanstack/react-query";
import { Users, Video, HardDrive, Activity } from "lucide-react";
import { api } from "@/services/api";
import { Card } from "@/components/ui/Card";
import { Skeleton } from "@/components/ui/Skeleton";
import { Badge } from "@/components/ui/Badge";
import { statusColor, formatDate } from "@/utils/format";

interface PlatformStats {
  total_users: number;
  active_users: number;
  total_meetings: number;
  total_storage_mb: number;
}

interface AdminMeeting {
  id: string;
  title: string;
  owner_id: string;
  status: string;
  created_at: string;
}

export default function Admin() {
  const { data: stats, isLoading: statsLoading } = useQuery({
    queryKey: ["admin-stats"],
    queryFn: async () => (await api.get<PlatformStats>("/admin/stats")).data,
  });

  const { data: meetings, isLoading: meetingsLoading } = useQuery({
    queryKey: ["admin-meetings"],
    queryFn: async () => (await api.get<AdminMeeting[]>("/admin/meetings", { params: { limit: 20 } })).data,
  });

  return (
    <div className="space-y-6 animate-fade-in">
      <h1 className="text-2xl font-bold text-white">Admin Panel</h1>

      <div className="grid grid-cols-2 gap-4 sm:grid-cols-4">
        {[
          { label: "Total Users", value: stats?.total_users, icon: Users },
          { label: "Active Users", value: stats?.active_users, icon: Activity },
          { label: "Total Meetings", value: stats?.total_meetings, icon: Video },
          { label: "Storage (MB)", value: stats?.total_storage_mb, icon: HardDrive },
        ].map(({ label, value, icon: Icon }) => (
          <Card key={label} className="p-4">
            <Icon className="h-5 w-5 text-brand-400" />
            {statsLoading ? <Skeleton className="mt-3 h-6 w-12" /> : <p className="mt-3 text-xl font-bold text-white">{value}</p>}
            <p className="mt-1 text-xs text-gray-500">{label}</p>
          </Card>
        ))}
      </div>

      <div>
        <h2 className="mb-3 text-lg font-semibold text-white">Recent Meetings (All Users)</h2>
        {meetingsLoading ? (
          <Skeleton className="h-64 w-full" />
        ) : (
          <Card className="overflow-hidden p-0">
            <table className="w-full text-sm">
              <thead className="border-b border-white/10 bg-white/5 text-left text-xs uppercase text-gray-500">
                <tr>
                  <th className="px-4 py-3">Title</th>
                  <th className="px-4 py-3">Owner ID</th>
                  <th className="px-4 py-3">Status</th>
                  <th className="px-4 py-3">Created</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-white/5">
                {meetings?.map((m) => (
                  <tr key={m.id}>
                    <td className="px-4 py-3 text-white">{m.title}</td>
                    <td className="px-4 py-3 font-mono text-xs text-gray-500">{m.owner_id.slice(0, 8)}...</td>
                    <td className="px-4 py-3"><Badge className={statusColor(m.status)}>{m.status}</Badge></td>
                    <td className="px-4 py-3 text-gray-500">{formatDate(m.created_at)}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </Card>
        )}
      </div>
    </div>
  );
}
