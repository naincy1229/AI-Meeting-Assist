import { api } from "./api";
import type {
  ChatMessage,
  DashboardStats,
  Folder,
  Meeting,
  MeetingListItem,
  Summary,
  Task,
  Transcript,
} from "@/types";

export interface UploadMeetingPayload {
  title: string;
  meeting_date: string;
  notes?: string;
  tags?: string[];
  folder_id?: string;
  participant_names?: string[];
  file: File;
}

export const meetingService = {
  async upload(payload: UploadMeetingPayload): Promise<Meeting> {
    const form = new FormData();
    form.append("title", payload.title);
    form.append("meeting_date", payload.meeting_date);
    if (payload.notes) form.append("notes", payload.notes);
    form.append("tags", (payload.tags || []).join(","));
    if (payload.folder_id) form.append("folder_id", payload.folder_id);
    form.append("participant_names", (payload.participant_names || []).join(","));
    form.append("file", payload.file);

    const { data } = await api.post<Meeting>("/meetings/upload", form, {
      headers: { "Content-Type": "multipart/form-data" },
    });
    return data;
  },

  async list(params: Record<string, string | number | boolean | undefined> = {}): Promise<MeetingListItem[]> {
    const { data } = await api.get<MeetingListItem[]>("/meetings", { params });
    return data;
  },

  async get(id: string): Promise<Meeting> {
    const { data } = await api.get<Meeting>(`/meetings/${id}`);
    return data;
  },

  async update(id: string, payload: Partial<Meeting>): Promise<Meeting> {
    const { data } = await api.patch<Meeting>(`/meetings/${id}`, payload);
    return data;
  },

  async remove(id: string): Promise<void> {
    await api.delete(`/meetings/${id}`);
  },

  async share(id: string): Promise<{ share_token: string; share_url: string }> {
    const { data } = await api.post(`/meetings/${id}/share`);
    return data;
  },

  async getTranscript(id: string): Promise<Transcript> {
    const { data } = await api.get<Transcript>(`/meetings/${id}/transcript`);
    return data;
  },

  async getSummary(id: string): Promise<Summary> {
    const { data } = await api.get<Summary>(`/meetings/${id}/summary`);
    return data;
  },

  async getTasks(id: string): Promise<Task[]> {
    const { data } = await api.get<Task[]>(`/meetings/${id}/tasks`);
    return data;
  },

  async updateTask(taskId: string, payload: Partial<Task>): Promise<Task> {
    const { data } = await api.patch<Task>(`/tasks/${taskId}`, payload);
    return data;
  },

  async chat(meeting_id: string, question: string): Promise<ChatMessage> {
    const { data } = await api.post("/chat", { meeting_id, question });
    return { role: "assistant", content: data.answer, sources: data.sources };
  },

  async generateFollowUpEmail(meeting_id: string, tone: string, recipient_name?: string) {
    const { data } = await api.post("/follow-up-email", { meeting_id, tone, recipient_name });
    return data as { subject: string; body: string };
  },

  async dashboardStats(): Promise<DashboardStats> {
    const { data } = await api.get<DashboardStats>("/analytics/dashboard");
    return data;
  },

  async meetingAnalytics(id: string) {
    const { data } = await api.get(`/analytics/meetings/${id}`);
    return data;
  },

  async listFolders(): Promise<Folder[]> {
    const { data } = await api.get<Folder[]>("/folders");
    return data;
  },

  async createFolder(name: string, color = "#6366f1"): Promise<Folder> {
    const { data } = await api.post<Folder>("/folders", { name, color });
    return data;
  },

  exportTranscriptUrl(id: string, format: string): string {
    return `${api.defaults.baseURL}/meetings/${id}/transcript/export?format=${format}`;
  },

  exportSummaryUrl(id: string, format: string): string {
    return `${api.defaults.baseURL}/meetings/${id}/summary/export?format=${format}`;
  },
};
