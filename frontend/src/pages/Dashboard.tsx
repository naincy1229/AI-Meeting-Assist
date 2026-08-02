import { useQuery } from "@tanstack/react-query";
import { Link } from "react-router-dom";
import { Video, Clock, Zap, CheckSquare, AlertTriangle, TrendingUp, Plus } from "lucide-react";
import { meetingService } from "@/services/meetingService";
import { Card } from "@/components/ui/Card";
import { Skeleton } from "@/components/ui/Skeleton";
import { Badge } from "@/components/ui/Badge";
import { EmptyState } from "@/components/ui/EmptyState";
import { useAuth } from "@/contexts/AuthContext";
import { formatDate, formatDuration, statusColor } from "@/utils/format";

const statCards = [
  { key: "total_meetings" as const, label: "Total Meetings", icon: Video, suffix: "" },
  { key: "total_hours" as const, label: "Total Hours", icon: Clock, suffix: "h" },
  { key: "ai_credits_remaining" as const, label: "AI Credits", icon: Zap, suffix: "" },
  { key: "pending_tasks" as const, label: "Pending Tasks", icon: CheckSquare, suffix: "" },
  { key: "overdue_tasks" as const, label: "Overdue Tasks", icon: AlertTriangle, suffix: "" },
  { key: "meetings_this_week" as const, label: "This Week", icon: TrendingUp, suffix: "" },
];

export default function Dashboard() {
  const { user } = useAuth();
  const { data: stats, isLoading: statsLoading } = useQuery({
    queryKey: ["dashboard-stats"],
    queryFn: meetingService.dashboardStats,
  });
  const { data: recentMeetings, isLoading: meetingsLoading } = useQuery({
    queryKey: ["meetings", "recent"],
    queryFn: () => meetingService.list({ limit: 5 }),
  });

  return (
    <div className="space-y-8 animate-fade-in">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold text-white">Welcome back, {user?.full_name?.split(" ")[0]} 👋</h1>
          <p className="mt-1 text-sm text-gray-500">Here's what's happening with your meetings.</p>
        </div>
        <Link to="/meetings?upload=1" className="btn-primary">
          <Plus className="h-4 w-4" /> New Meeting
        </Link>
      </div>

      <div className="grid grid-cols-2 gap-4 sm:grid-cols-3 lg:grid-cols-6">
        {statCards.map(({ key, label, icon: Icon, suffix }) => (
          <Card key={key} className="p-4">
            <Icon className="h-5 w-5 text-brand-400" />
            {statsLoading ? (
              <Skeleton className="mt-3 h-6 w-12" />
            ) : (
              <p className="mt-3 text-xl font-bold text-white">
                {stats?.[key]}
                {suffix}
              </p>
            )}
            <p className="mt-1 text-xs text-gray-500">{label}</p>
          </Card>
        ))}
      </div>

      <div>
        <div className="mb-4 flex items-center justify-between">
          <h2 className="text-lg font-semibold text-white">Recent Meetings</h2>
          <Link to="/meetings" className="text-sm text-brand-400 hover:underline">View all</Link>
        </div>

        {meetingsLoading ? (
          <div className="space-y-3">
            {[...Array(3)].map((_, i) => <Skeleton key={i} className="h-20 w-full" />)}
          </div>
        ) : !recentMeetings?.length ? (
          <EmptyState
            icon={Video}
            title="No meetings yet"
            description="Upload your first meeting recording to get started with AI transcription and summaries."
            actionLabel="Upload a meeting"
            onAction={() => (window.location.href = "/meetings?upload=1")}
          />
        ) : (
          <div className="space-y-3">
            {recentMeetings.map((m) => (
              <Link key={m.id} to={`/meetings/${m.id}`}>
                <Card className="flex items-center justify-between p-4 transition-colors hover:bg-white/10">
                  <div>
                    <p className="font-medium text-white">{m.title}</p>
                    <p className="mt-1 text-xs text-gray-500">
                      {formatDate(m.meeting_date)} · {formatDuration(m.duration_seconds)}
                    </p>
                  </div>
                  <Badge className={statusColor(m.status)}>{m.status}</Badge>
                </Card>
              </Link>
            ))}
          </div>
        )}
      </div>
    </div>
  );
}
