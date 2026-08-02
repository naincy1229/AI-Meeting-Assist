export type MeetingStatus =
  | "uploaded" | "processing" | "transcribing" | "summarizing" | "completed" | "failed" | "archived";

export type TaskStatus = "todo" | "in_progress" | "done" | "blocked";
export type TaskPriority = "low" | "medium" | "high" | "urgent";

export interface User {
  id: string;
  full_name: string;
  email: string;
  role: "user" | "admin";
  is_active: boolean;
  is_email_verified: boolean;
  ai_credits: number;
  timezone: string;
  language: string;
  theme: string;
  avatar_url: string | null;
  created_at: string;
}

export interface Participant {
  id: string;
  name: string;
  email: string | null;
  speaker_label: string | null;
}

export interface Meeting {
  id: string;
  title: string;
  notes: string | null;
  tags: string[];
  meeting_date: string;
  duration_seconds: number | null;
  source_type: string;
  status: MeetingStatus;
  is_archived: boolean;
  is_favorite: boolean;
  is_shared: boolean;
  folder_id: string | null;
  error_message: string | null;
  created_at: string;
  participants: Participant[];
}

export interface MeetingListItem {
  id: string;
  title: string;
  meeting_date: string;
  duration_seconds: number | null;
  status: MeetingStatus;
  is_favorite: boolean;
  is_archived: boolean;
  tags: string[];
  created_at: string;
}

export interface TranscriptSegment {
  speaker: string;
  start: number;
  end: number;
  text: string;
  confidence: number | null;
}

export interface Transcript {
  id: string;
  meeting_id: string;
  full_text: string;
  segments: TranscriptSegment[];
  language: string | null;
  average_confidence: number | null;
  created_at: string;
}

export interface Summary {
  id: string;
  meeting_id: string;
  one_line_summary: string | null;
  executive_summary: string | null;
  detailed_summary: string | null;
  bullet_summary: string[];
  key_decisions: string[];
  key_discussion_points: string[];
  risks: string[];
  important_topics: string[];
  sentiment: { overall: string; score: number; breakdown: string } | null;
}

export interface Task {
  id: string;
  meeting_id: string;
  title: string;
  description: string | null;
  owner_name: string | null;
  priority: TaskPriority;
  status: TaskStatus;
  deadline: string | null;
  created_at: string;
}

export interface Folder {
  id: string;
  name: string;
  color: string;
  created_at: string;
  meeting_count: number;
}

export interface Notification {
  id: string;
  type: string;
  title: string;
  message: string;
  is_read: boolean;
  related_meeting_id: string | null;
  created_at: string;
}

export interface DashboardStats {
  total_meetings: number;
  total_hours: number;
  ai_credits_remaining: number;
  pending_tasks: number;
  overdue_tasks: number;
  meetings_this_week: number;
}

export interface ChatMessage {
  role: "user" | "assistant";
  content: string;
  sources?: { chunk_text: string; relevance_score: number }[];
}
