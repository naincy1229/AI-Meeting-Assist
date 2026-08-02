import { useState } from "react";
import { useSearchParams, Link } from "react-router-dom";
import { useQuery } from "@tanstack/react-query";
import { Plus, Video, Star, Archive, Search } from "lucide-react";
import { meetingService } from "@/services/meetingService";
import { UploadMeetingModal } from "@/components/meetings/UploadMeetingModal";
import { Card } from "@/components/ui/Card";
import { Badge } from "@/components/ui/Badge";
import { Skeleton } from "@/components/ui/Skeleton";
import { EmptyState } from "@/components/ui/EmptyState";
import { Button } from "@/components/ui/Button";
import { formatDate, formatDuration, statusColor } from "@/utils/format";

export default function MeetingList() {
  const [params, setParams] = useSearchParams();
  const [showUpload, setShowUpload] = useState(params.get("upload") === "1");
  const [filter, setFilter] = useState<"all" | "favorites" | "archived">("all");
  const keyword = params.get("keyword") || "";

  const { data: meetings, isLoading } = useQuery({
    queryKey: ["meetings", filter, keyword],
    queryFn: () =>
      meetingService.list({
        keyword: keyword || undefined,
        is_favorite: filter === "favorites" ? true : undefined,
        is_archived: filter === "archived" ? true : undefined,
        limit: 50,
      }),
  });

  const closeUpload = () => {
    setShowUpload(false);
    params.delete("upload");
    setParams(params);
  };

  return (
    <div className="space-y-6 animate-fade-in">
      <div className="flex items-center justify-between">
        <h1 className="text-2xl font-bold text-white">Meetings</h1>
        <Button onClick={() => setShowUpload(true)}>
          <Plus className="h-4 w-4" /> New Meeting
        </Button>
      </div>

      {keyword && (
        <div className="flex items-center gap-2 text-sm text-gray-400">
          <Search className="h-4 w-4" /> Results for "{keyword}"
        </div>
      )}

      <div className="flex gap-2">
        {(["all", "favorites", "archived"] as const).map((f) => (
          <button
            key={f}
            onClick={() => setFilter(f)}
            className={`rounded-lg px-3 py-1.5 text-sm font-medium capitalize transition-colors ${
              filter === f ? "bg-brand-600 text-white" : "glass text-gray-400 hover:text-gray-200"
            }`}
          >
            {f}
          </button>
        ))}
      </div>

      {isLoading ? (
        <div className="grid grid-cols-1 gap-4 sm:grid-cols-2 lg:grid-cols-3">
          {[...Array(6)].map((_, i) => <Skeleton key={i} className="h-40 w-full" />)}
        </div>
      ) : !meetings?.length ? (
        <EmptyState
          icon={Video}
          title="No meetings found"
          description="Try a different filter, or upload a new meeting to get started."
          actionLabel="Upload a meeting"
          onAction={() => setShowUpload(true)}
        />
      ) : (
        <div className="grid grid-cols-1 gap-4 sm:grid-cols-2 lg:grid-cols-3">
          {meetings.map((m) => (
            <Link key={m.id} to={`/meetings/${m.id}`}>
              <Card className="flex h-full flex-col justify-between p-5 transition-colors hover:bg-white/10">
                <div>
                  <div className="flex items-start justify-between">
                    <h3 className="font-semibold text-white line-clamp-2">{m.title}</h3>
                    {m.is_favorite && <Star className="h-4 w-4 shrink-0 fill-amber-400 text-amber-400" />}
                    {m.is_archived && <Archive className="h-4 w-4 shrink-0 text-gray-500" />}
                  </div>
                  <p className="mt-1 text-xs text-gray-500">
                    {formatDate(m.meeting_date)} · {formatDuration(m.duration_seconds)}
                  </p>
                  {m.tags.length > 0 && (
                    <div className="mt-3 flex flex-wrap gap-1.5">
                      {m.tags.slice(0, 3).map((t) => (
                        <span key={t} className="rounded-full bg-white/5 px-2 py-0.5 text-xs text-gray-400">#{t}</span>
                      ))}
                    </div>
                  )}
                </div>
                <Badge className={`mt-4 w-fit ${statusColor(m.status)}`}>{m.status}</Badge>
              </Card>
            </Link>
          ))}
        </div>
      )}

      {showUpload && <UploadMeetingModal onClose={closeUpload} />}
    </div>
  );
}
