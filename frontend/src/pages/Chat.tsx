import { useState, useEffect, useRef } from "react";
import { useSearchParams } from "react-router-dom";
import { useQuery, useMutation } from "@tanstack/react-query";
import { Send, MessageSquare, Sparkles } from "lucide-react";
import { meetingService } from "@/services/meetingService";
import { Card } from "@/components/ui/Card";
import { Button } from "@/components/ui/Button";
import type { ChatMessage } from "@/types";

const SUGGESTED_QUESTIONS = [
  "What decisions were taken?",
  "What are the action items?",
  "What was the overall sentiment?",
  "What budget was discussed?",
];

export default function Chat() {
  const [params, setParams] = useSearchParams();
  const meetingId = params.get("meeting") || "";
  const [question, setQuestion] = useState("");
  const [messages, setMessages] = useState<ChatMessage[]>([]);
  const bottomRef = useRef<HTMLDivElement>(null);

  const { data: meetings } = useQuery({ queryKey: ["meetings", "chat-select"], queryFn: () => meetingService.list({ limit: 50 }) });

  const chatMutation = useMutation({
    mutationFn: (q: string) => meetingService.chat(meetingId, q),
    onSuccess: (response) => setMessages((prev) => [...prev, response]),
  });

  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [messages]);

  const send = (q: string) => {
    if (!q.trim() || !meetingId) return;
    setMessages((prev) => [...prev, { role: "user", content: q }]);
    chatMutation.mutate(q);
    setQuestion("");
  };

  return (
    <div className="flex h-[calc(100vh-6rem)] flex-col animate-fade-in">
      <div className="mb-4 flex items-center justify-between">
        <h1 className="text-2xl font-bold text-white">Chat with your meeting</h1>
        <select
          value={meetingId}
          onChange={(e) => { setParams({ meeting: e.target.value }); setMessages([]); }}
          className="input-field w-64"
        >
          <option value="">Select a meeting...</option>
          {meetings?.filter((m) => m.status === "completed").map((m) => (
            <option key={m.id} value={m.id}>{m.title}</option>
          ))}
        </select>
      </div>

      <Card className="flex flex-1 flex-col overflow-hidden p-0">
        <div className="flex-1 space-y-4 overflow-y-auto p-6">
          {!meetingId ? (
            <div className="flex h-full flex-col items-center justify-center text-center">
              <MessageSquare className="h-10 w-10 text-gray-600" />
              <p className="mt-3 text-sm text-gray-500">Select a meeting above to start chatting</p>
            </div>
          ) : messages.length === 0 ? (
            <div className="flex h-full flex-col items-center justify-center gap-3 text-center">
              <Sparkles className="h-10 w-10 text-brand-500" />
              <p className="text-sm text-gray-500">Ask anything about this meeting</p>
              <div className="mt-2 flex flex-wrap justify-center gap-2">
                {SUGGESTED_QUESTIONS.map((q) => (
                  <button key={q} onClick={() => send(q)} className="btn-secondary text-xs">
                    {q}
                  </button>
                ))}
              </div>
            </div>
          ) : (
            messages.map((m, i) => (
              <div key={i} className={`flex ${m.role === "user" ? "justify-end" : "justify-start"}`}>
                <div className={`max-w-[75%] rounded-2xl px-4 py-3 text-sm ${m.role === "user" ? "bg-brand-600 text-white" : "glass text-gray-200"}`}>
                  {m.content}
                  {m.sources && m.sources.length > 0 && (
                    <div className="mt-2 border-t border-white/10 pt-2 text-xs text-gray-400">
                      Sources: {m.sources.length} transcript excerpt{m.sources.length > 1 ? "s" : ""}
                    </div>
                  )}
                </div>
              </div>
            ))
          )}
          {chatMutation.isPending && (
            <div className="flex justify-start">
              <div className="glass rounded-2xl px-4 py-3 text-sm text-gray-400">Thinking...</div>
            </div>
          )}
          <div ref={bottomRef} />
        </div>

        <form
          onSubmit={(e) => { e.preventDefault(); send(question); }}
          className="flex items-center gap-3 border-t border-white/10 p-4"
        >
          <input
            value={question}
            onChange={(e) => setQuestion(e.target.value)}
            disabled={!meetingId}
            placeholder={meetingId ? "Ask a question about this meeting..." : "Select a meeting first"}
            className="input-field flex-1"
          />
          <Button type="submit" disabled={!meetingId || !question.trim()}>
            <Send className="h-4 w-4" />
          </Button>
        </form>
      </Card>
    </div>
  );
}
