import { useState } from "react";
import { X, UploadCloud } from "lucide-react";
import { useMutation, useQueryClient } from "@tanstack/react-query";
import { meetingService } from "@/services/meetingService";
import { getApiErrorMessage } from "@/services/api";
import { Input } from "@/components/ui/Input";
import { Button } from "@/components/ui/Button";

export function UploadMeetingModal({ onClose }: { onClose: () => void }) {
  const queryClient = useQueryClient();
  const [title, setTitle] = useState("");
  const [meetingDate, setMeetingDate] = useState(new Date().toISOString().slice(0, 16));
  const [tags, setTags] = useState("");
  const [participants, setParticipants] = useState("");
  const [file, setFile] = useState<File | null>(null);
  const [error, setError] = useState("");

  const mutation = useMutation({
    mutationFn: () =>
      meetingService.upload({
        title,
        meeting_date: new Date(meetingDate).toISOString(),
        tags: tags.split(",").map((t) => t.trim()).filter(Boolean),
        participant_names: participants.split(",").map((p) => p.trim()).filter(Boolean),
        file: file as File,
      }),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["meetings"] });
      onClose();
    },
    onError: (err) => setError(getApiErrorMessage(err)),
  });

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    if (!file) {
      setError("Please choose an audio or video file");
      return;
    }
    setError("");
    mutation.mutate();
  };

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center bg-black/60 p-4 animate-fade-in">
      <div className="w-full max-w-lg rounded-2xl border border-white/10 bg-gray-900 p-6 shadow-2xl">
        <div className="mb-6 flex items-center justify-between">
          <h2 className="text-lg font-semibold text-white">Upload Meeting</h2>
          <button onClick={onClose} className="rounded-lg p-1.5 text-gray-500 hover:bg-white/5">
            <X className="h-5 w-5" />
          </button>
        </div>

        <form onSubmit={handleSubmit} className="space-y-4">
          {error && <p className="rounded-lg bg-red-500/10 px-3 py-2 text-sm text-red-400">{error}</p>}

          <Input label="Meeting title" value={title} onChange={(e) => setTitle(e.target.value)} placeholder="Weekly Sync" required />
          <Input label="Meeting date & time" type="datetime-local" value={meetingDate} onChange={(e) => setMeetingDate(e.target.value)} required />
          <Input label="Tags (comma-separated)" value={tags} onChange={(e) => setTags(e.target.value)} placeholder="sprint, planning" />
          <Input label="Participants (comma-separated)" value={participants} onChange={(e) => setParticipants(e.target.value)} placeholder="Alice, Bob" />

          <div>
            <label className="mb-1.5 block text-sm font-medium text-gray-300">Audio or video file</label>
            <label className="flex cursor-pointer flex-col items-center justify-center rounded-lg border border-dashed border-white/20 py-8 text-center hover:border-brand-500">
              <UploadCloud className="h-8 w-8 text-gray-500" />
              <span className="mt-2 text-sm text-gray-400">{file ? file.name : "Click to select a file"}</span>
              <input type="file" accept="audio/*,video/*" className="hidden" onChange={(e) => setFile(e.target.files?.[0] || null)} />
            </label>
          </div>

          <div className="flex justify-end gap-3 pt-2">
            <Button type="button" variant="secondary" onClick={onClose}>Cancel</Button>
            <Button type="submit" isLoading={mutation.isPending}>Upload & Process</Button>
          </div>
        </form>
      </div>
    </div>
  );
}
