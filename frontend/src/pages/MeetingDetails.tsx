import { useState } from "react";
import { useParams, Link } from "react-router-dom";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import {
  Star, Archive, Share2, Trash2, Download, MessageSquare, Mail,
  FileText, CheckSquare, BarChart3, ArrowLeft, Loader2,
} from "lucide-react";
import { meetingService } from "@/services/meetingService";
import { Card } from "@/components/ui/Card";
import { Badge } from "@/components/ui/Badge";
import { Button } from "@/components/ui/Button";
import { Skeleton } from "@/components/ui/Skeleton";
import { formatDate, formatDuration, priorityColor, statusColor } from "@/utils/format";
import type { TaskStatus } from "@/types";

type Tab = "summary" | "transcript" | "tasks";

export default function MeetingDetails() {
  const { id } = useParams<{ id: string }>();
  const meetingId = id as string;
  const queryClient = useQueryClient();
  const [tab, setTab] = useState<Tab>("summary");
  const [emailDraft, setEmailDraft] = useState<{ subject: string; body: string } | null>(null);
  const [emailTone, setEmailTone] = useState("professional");

  const { data: meeting, isLoading } = useQuery({
    queryKey: ["meeting", meetingId],
    queryFn: () => meetingService.get(meetingId),
    refetchInterval: (query) => (query.state.data?.status && !["completed", "failed"].includes(query.state.data.status) ? 4000 : false),
  });

  const { data: summary } = useQuery({
    queryKey: ["meeting", meetingId, "summary"],
    queryFn: () => meetingService.getSummary(meetingId),
    enabled: meeting?.status === "completed",
  });

  const { data: transcript } = useQuery({
    queryKey: ["meeting", meetingId, "transcript"],
    queryFn: () => meetingService.getTranscript(meetingId),
    enabled: meeting?.status === "completed" && tab === "transcript",
  });

  const { data: tasks } = useQuery({
    queryKey: ["meeting", meetingId, "tasks"],
    queryFn: () => meetingService.getTasks(meetingId),
    enabled: meeting?.status === "completed",
  });

  const updateMutation = useMutation({
    mutationFn: (payload: Partial<typeof meeting>) => meetingService.update(meetingId, payload as any),
    onSuccess: () => queryClient.invalidateQueries({ queryKey: ["meeting", meetingId] }),
  });

  const taskMutation = useMutation({
    mutationFn: ({ taskId, status }: { taskId: string; status: TaskStatus }) => meetingService.updateTask(taskId, { status }),
    onSuccess: () => queryClient.invalidateQueries({ queryKey: ["meeting", meetingId, "tasks"] }),
  });

  const emailMutation = useMutation({
    mutationFn: () => meetingService.generateFollowUpEmail(meetingId, emailTone),
    onSuccess: (data) => setEmailDraft(data),
  });

  if (isLoading || !meeting) {
    return (
      <div className="space-y-4">
        <Skeleton className="h-8 w-64" />
        <Skeleton className="h-40 w-full" />
      </div>
    );
  }

  const inProgress = !["completed", "failed"].includes(meeting.status);

  return (
    <div className="space-y-6 animate-fade-in">
      <Link to="/meetings" className="inline-flex items-center gap-1 text-sm text-gray-500 hover:text-gray-300">
        <ArrowLeft className="h-4 w-4" /> Back to meetings
      </Link>

      <div className="flex flex-wrap items-start justify-between gap-4">
        <div>
          <div className="flex items-center gap-3">
            <h1 className="text-2xl font-bold text-white">{meeting.title}</h1>
            <Badge className={statusColor(meeting.status)}>{meeting.status}</Badge>
          </div>
          <p className="mt-1 text-sm text-gray-500">
            {formatDate(meeting.meeting_date)} · {formatDuration(meeting.duration_seconds)}
            {meeting.participants.length > 0 && ` · ${meeting.participants.map((p) => p.name).join(", ")}`}
          </p>
        </div>

        <div className="flex gap-2">
          <Button variant="secondary" onClick={() => updateMutation.mutate({ is_favorite: !meeting.is_favorite })}>
            <Star className={`h-4 w-4 ${meeting.is_favorite ? "fill-amber-400 text-amber-400" : ""}`} />
          </Button>
          <Button variant="secondary" onClick={() => updateMutation.mutate({ is_archived: !meeting.is_archived })}>
            <Archive className="h-4 w-4" />
          </Button>
          <Button variant="secondary" onClick={() => meetingService.share(meetingId)}>
            <Share2 className="h-4 w-4" />
          </Button>
          <Button variant="danger" onClick={() => meetingService.remove(meetingId)}>
            <Trash2 className="h-4 w-4" />
          </Button>
        </div>
      </div>

      {inProgress && (
        <Card className="flex items-center gap-3 p-4">
          <Loader2 className="h-5 w-5 animate-spin text-brand-400" />
          <p className="text-sm text-gray-300">
            Your meeting is being processed ({meeting.status.replace("_", " ")})... This page will update automatically.
          </p>
        </Card>
      )}

      {meeting.status === "failed" && (
        <Card className="border-red-500/30 bg-red-500/5 p-4">
          <p className="text-sm text-red-400">Processing failed: {meeting.error_message}</p>
        </Card>
      )}

      {meeting.status === "completed" && (
        <>
          <div className="flex gap-2 border-b border-white/10">
            {[
              { key: "summary" as const, label: "Summary", icon: FileText },
              { key: "transcript" as const, label: "Transcript", icon: MessageSquare },
              { key: "tasks" as const, label: "Action Items", icon: CheckSquare },
            ].map(({ key, label, icon: Icon }) => (
              <button
                key={key}
                onClick={() => setTab(key)}
                className={`flex items-center gap-2 border-b-2 px-4 py-2.5 text-sm font-medium transition-colors ${
                  tab === key ? "border-brand-500 text-brand-400" : "border-transparent text-gray-500 hover:text-gray-300"
                }`}
              >
                <Icon className="h-4 w-4" /> {label}
              </button>
            ))}
          </div>

          {tab === "summary" && summary && (
            <div className="space-y-6">
              <Card className="p-6">
                <p className="text-sm font-medium text-brand-400">One-line summary</p>
                <p className="mt-2 text-lg text-white">{summary.one_line_summary}</p>
              </Card>

              <div className="grid grid-cols-1 gap-6 md:grid-cols-2">
                <Card className="p-6">
                  <h3 className="font-semibold text-white">Executive Summary</h3>
                  <p className="mt-2 text-sm text-gray-400">{summary.executive_summary}</p>
                </Card>
                <Card className="p-6">
                  <h3 className="font-semibold text-white">Key Decisions</h3>
                  <ul className="mt-2 space-y-1 text-sm text-gray-400">
                    {summary.key_decisions.map((d, i) => <li key={i}>• {d}</li>)}
                  </ul>
                </Card>
                <Card className="p-6">
                  <h3 className="font-semibold text-white">Discussion Points</h3>
                  <ul className="mt-2 space-y-1 text-sm text-gray-400">
                    {summary.key_discussion_points.map((d, i) => <li key={i}>• {d}</li>)}
                  </ul>
                </Card>
                <Card className="p-6">
                  <h3 className="font-semibold text-white">Risks</h3>
                  <ul className="mt-2 space-y-1 text-sm text-gray-400">
                    {summary.risks.map((d, i) => <li key={i}>• {d}</li>)}
                  </ul>
                </Card>
              </div>

              <Card className="p-6">
                <h3 className="font-semibold text-white">Detailed Summary</h3>
                <p className="mt-2 whitespace-pre-line text-sm text-gray-400">{summary.detailed_summary}</p>
              </Card>

              <div className="flex flex-wrap gap-3">
                <a href={meetingService.exportSummaryUrl(meetingId, "pdf")} className="btn-secondary">
                  <Download className="h-4 w-4" /> Export PDF
                </a>
                <a href={meetingService.exportSummaryUrl(meetingId, "docx")} className="btn-secondary">
                  <Download className="h-4 w-4" /> Export DOCX
                </a>
                <a href={meetingService.exportSummaryUrl(meetingId, "md")} className="btn-secondary">
                  <Download className="h-4 w-4" /> Export Markdown
                </a>
                <Link to={`/chat?meeting=${meetingId}`} className="btn-secondary">
                  <MessageSquare className="h-4 w-4" /> Chat with this meeting
                </Link>
              </div>

              <Card className="p-6">
                <div className="flex items-center justify-between">
                  <h3 className="flex items-center gap-2 font-semibold text-white">
                    <Mail className="h-4 w-4" /> Follow-up Email
                  </h3>
                  <div className="flex gap-2">
                    <select
                      value={emailTone}
                      onChange={(e) => setEmailTone(e.target.value)}
                      className="input-field w-auto text-xs"
                    >
                      {["professional", "friendly", "client", "manager", "team"].map((t) => (
                        <option key={t} value={t}>{t}</option>
                      ))}
                    </select>
                    <Button onClick={() => emailMutation.mutate()} isLoading={emailMutation.isPending}>
                      Generate
                    </Button>
                  </div>
                </div>
                {emailDraft && (
                  <div className="mt-4 space-y-2">
                    <input
                      className="input-field font-medium"
                      value={emailDraft.subject}
                      onChange={(e) => setEmailDraft({ ...emailDraft, subject: e.target.value })}
                    />
                    <textarea
                      className="input-field min-h-[200px]"
                      value={emailDraft.body}
                      onChange={(e) => setEmailDraft({ ...emailDraft, body: e.target.value })}
                    />
                  </div>
                )}
              </Card>
            </div>
          )}

          {tab === "transcript" && (
            <Card className="max-h-[600px] overflow-y-auto p-6">
              <div className="mb-4 flex justify-end gap-2">
                <a href={meetingService.exportTranscriptUrl(meetingId, "txt")} className="btn-secondary text-xs">
                  <Download className="h-3.5 w-3.5" /> TXT
                </a>
                <a href={meetingService.exportTranscriptUrl(meetingId, "json")} className="btn-secondary text-xs">
                  <Download className="h-3.5 w-3.5" /> JSON
                </a>
              </div>
              {!transcript ? (
                <Skeleton className="h-64 w-full" />
              ) : (
                <div className="space-y-4">
                  {transcript.segments.map((seg, i) => (
                    <div key={i} className="flex gap-3">
                      <span className="w-24 shrink-0 text-xs font-medium text-brand-400">{seg.speaker}</span>
                      <div>
                        <p className="text-sm text-gray-300">{seg.text}</p>
                        <p className="mt-0.5 text-xs text-gray-600">
                          {Math.floor(seg.start / 60)}:{String(Math.floor(seg.start % 60)).padStart(2, "0")}
                        </p>
                      </div>
                    </div>
                  ))}
                </div>
              )}
            </Card>
          )}

          {tab === "tasks" && (
            <div className="space-y-3">
              {!tasks?.length ? (
                <p className="text-sm text-gray-500">No action items detected for this meeting.</p>
              ) : (
                tasks.map((task) => (
                  <Card key={task.id} className="flex items-center justify-between p-4">
                    <div>
                      <p className="font-medium text-white">{task.title}</p>
                      <p className="mt-1 text-xs text-gray-500">
                        {task.owner_name || "Unassigned"}
                        {task.deadline && ` · Due ${formatDate(task.deadline)}`}
                      </p>
                    </div>
                    <div className="flex items-center gap-2">
                      <Badge className={priorityColor(task.priority)}>{task.priority}</Badge>
                      <select
                        value={task.status}
                        onChange={(e) => taskMutation.mutate({ taskId: task.id, status: e.target.value as TaskStatus })}
                        className="input-field w-auto text-xs"
                      >
                        {["todo", "in_progress", "done", "blocked"].map((s) => (
                          <option key={s} value={s}>{s.replace("_", " ")}</option>
                        ))}
                      </select>
                    </div>
                  </Card>
                ))
              )}
            </div>
          )}
        </>
      )}
    </div>
  );
}
