import { Link } from "react-router-dom";
import { motion } from "framer-motion";
import { Sparkles, Mic, FileText, CheckSquare, MessageSquare, BarChart3 } from "lucide-react";

const features = [
  { icon: Mic, title: "AI Transcription", desc: "Speaker detection, timestamps, and punctuation — powered by Whisper." },
  { icon: FileText, title: "Smart Summaries", desc: "Executive, detailed, and bullet summaries generated automatically." },
  { icon: CheckSquare, title: "Action Items", desc: "Tasks, owners, and deadlines extracted from every conversation." },
  { icon: MessageSquare, title: "Chat With Meetings", desc: "Ask questions and get answers grounded in your transcripts." },
  { icon: BarChart3, title: "Analytics", desc: "Speaking time, sentiment, and topic trends across every meeting." },
  { icon: Sparkles, title: "Follow-up Emails", desc: "Editable, tone-matched emails drafted in seconds." },
];

export default function Landing() {
  return (
    <div className="min-h-screen bg-gray-950 text-gray-100">
      <header className="mx-auto flex max-w-7xl items-center justify-between px-6 py-6">
        <div className="flex items-center gap-2">
          <div className="flex h-9 w-9 items-center justify-center rounded-xl bg-brand-600">
            <Sparkles className="h-5 w-5 text-white" />
          </div>
          <span className="text-lg font-semibold">MeetingAI</span>
        </div>
        <nav className="flex items-center gap-3">
          <Link to="/pricing" className="btn-secondary">Pricing</Link>
          <Link to="/login" className="btn-secondary">Log in</Link>
          <Link to="/register" className="btn-primary">Get Started</Link>
        </nav>
      </header>

      <section className="mx-auto max-w-4xl px-6 py-24 text-center">
        <motion.h1
          initial={{ opacity: 0, y: 10 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.5 }}
          className="text-5xl font-bold tracking-tight sm:text-6xl"
        >
          Meetings that <span className="text-brand-400">summarize themselves</span>
        </motion.h1>
        <p className="mx-auto mt-6 max-w-2xl text-lg text-gray-400">
          Record, transcribe, and analyze every meeting automatically. Get action items,
          follow-up emails, and a searchable AI chat over your entire meeting history.
        </p>
        <div className="mt-10 flex justify-center gap-4">
          <Link to="/register" className="btn-primary px-6 py-3 text-base">Start free</Link>
          <Link to="/pricing" className="btn-secondary px-6 py-3 text-base">See pricing</Link>
        </div>
      </section>

      <section className="mx-auto max-w-7xl px-6 pb-24">
        <div className="grid grid-cols-1 gap-6 sm:grid-cols-2 lg:grid-cols-3">
          {features.map((f, i) => (
            <motion.div
              key={f.title}
              initial={{ opacity: 0, y: 12 }}
              whileInView={{ opacity: 1, y: 0 }}
              viewport={{ once: true }}
              transition={{ duration: 0.4, delay: i * 0.05 }}
              className="card"
            >
              <f.icon className="h-8 w-8 text-brand-400" />
              <h3 className="mt-4 text-lg font-semibold">{f.title}</h3>
              <p className="mt-2 text-sm text-gray-400">{f.desc}</p>
            </motion.div>
          ))}
        </div>
      </section>

      <footer className="border-t border-white/10 py-8 text-center text-sm text-gray-500">
        © {new Date().getFullYear()} MeetingAI. All rights reserved.
      </footer>
    </div>
  );
}
