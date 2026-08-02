import { useQuery } from "@tanstack/react-query";
import { BarChart, Bar, XAxis, YAxis, ResponsiveContainer, Tooltip, PieChart, Pie, Cell } from "recharts";
import { meetingService } from "@/services/meetingService";
import { Card } from "@/components/ui/Card";
import { Skeleton } from "@/components/ui/Skeleton";

const COLORS = ["#6366f1", "#818cf8", "#a5b4fc", "#c7d2fe", "#4338ca"];

export default function Analytics() {
  const { data: stats, isLoading } = useQuery({ queryKey: ["dashboard-stats"], queryFn: meetingService.dashboardStats });
  const { data: meetings } = useQuery({ queryKey: ["meetings", "analytics"], queryFn: () => meetingService.list({ limit: 50 }) });

  const durationData = (meetings || [])
    .filter((m) => m.duration_seconds)
    .slice(0, 8)
    .map((m) => ({ name: m.title.slice(0, 15), minutes: Math.round((m.duration_seconds || 0) / 60) }));

  const statusCounts = (meetings || []).reduce<Record<string, number>>((acc, m) => {
    acc[m.status] = (acc[m.status] || 0) + 1;
    return acc;
  }, {});
  const pieData = Object.entries(statusCounts).map(([name, value]) => ({ name, value }));

  return (
    <div className="space-y-6 animate-fade-in">
      <h1 className="text-2xl font-bold text-white">Analytics</h1>

      {isLoading ? (
        <Skeleton className="h-32 w-full" />
      ) : (
        <div className="grid grid-cols-2 gap-4 sm:grid-cols-4">
          {[
            { label: "Total Meetings", value: stats?.total_meetings },
            { label: "Total Hours", value: `${stats?.total_hours}h` },
            { label: "Pending Tasks", value: stats?.pending_tasks },
            { label: "Overdue Tasks", value: stats?.overdue_tasks },
          ].map((s) => (
            <Card key={s.label} className="p-4">
              <p className="text-2xl font-bold text-white">{s.value}</p>
              <p className="mt-1 text-xs text-gray-500">{s.label}</p>
            </Card>
          ))}
        </div>
      )}

      <div className="grid grid-cols-1 gap-6 lg:grid-cols-2">
        <Card className="p-6">
          <h3 className="mb-4 font-semibold text-white">Meeting Duration (minutes)</h3>
          <ResponsiveContainer width="100%" height={280}>
            <BarChart data={durationData}>
              <XAxis dataKey="name" stroke="#6b7280" fontSize={11} />
              <YAxis stroke="#6b7280" fontSize={11} />
              <Tooltip contentStyle={{ background: "#111827", border: "1px solid #374151", borderRadius: 8 }} />
              <Bar dataKey="minutes" fill="#6366f1" radius={[4, 4, 0, 0]} />
            </BarChart>
          </ResponsiveContainer>
        </Card>

        <Card className="p-6">
          <h3 className="mb-4 font-semibold text-white">Meeting Status Breakdown</h3>
          <ResponsiveContainer width="100%" height={280}>
            <PieChart>
              <Pie data={pieData} dataKey="value" nameKey="name" cx="50%" cy="50%" outerRadius={90} label>
                {pieData.map((_, i) => <Cell key={i} fill={COLORS[i % COLORS.length]} />)}
              </Pie>
              <Tooltip contentStyle={{ background: "#111827", border: "1px solid #374151", borderRadius: 8 }} />
            </PieChart>
          </ResponsiveContainer>
        </Card>
      </div>
    </div>
  );
}
