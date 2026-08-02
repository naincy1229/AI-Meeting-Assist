"""
Generates editable follow-up emails in five tones from a meeting's summary
and action items, via Gemini.
"""
import json
import logging

from langchain_core.messages import HumanMessage, SystemMessage

from app.services.llm_service import get_llm

logger = logging.getLogger(__name__)

TONE_INSTRUCTIONS = {
    "professional": "formal, polished, and neutral in tone, suitable for cross-company correspondence",
    "friendly": "warm, casual, and conversational while still clear about outcomes",
    "client": "client-facing, reassuring, emphasizes value delivered and next steps",
    "manager": "concise, results-oriented, upward-reporting tone suitable for a manager",
    "team": "informal, energetic, team-internal tone with light encouragement",
}

EMAIL_SYSTEM_PROMPT = """You write follow-up emails after business meetings. Respond ONLY with \
valid JSON (no markdown fences) matching exactly: {"subject": string, "body": string}. \
The body should be well-structured with a greeting, brief recap, key decisions, action items \
with owners/deadlines if available, and a closing line. Do not invent facts not present in the \
provided summary and tasks."""


def _parse_json_response(raw: str) -> dict:
    cleaned = raw.strip()
    if cleaned.startswith("```"):
        cleaned = cleaned.strip("`")
        if cleaned.lower().startswith("json"):
            cleaned = cleaned[4:]
    return json.loads(cleaned.strip())


class EmailGeneratorService:
    def __init__(self):
        self.llm = get_llm(temperature=0.4)

    def generate(
        self,
        meeting_title: str,
        executive_summary: str,
        key_decisions: list[str],
        tasks: list[dict],
        tone: str = "professional",
        recipient_name: str | None = None,
    ) -> dict:
        tone_desc = TONE_INSTRUCTIONS.get(tone, TONE_INSTRUCTIONS["professional"])
        greeting_target = recipient_name or "the team"

        prompt = f"""Meeting: {meeting_title}
Tone: {tone_desc}
Recipient: {greeting_target}

Executive summary: {executive_summary}

Key decisions:
{chr(10).join(f"- {d}" for d in key_decisions) or "None recorded"}

Action items:
{chr(10).join(f"- {t['title']} (Owner: {t.get('owner_name') or 'Unassigned'}, Deadline: {t.get('deadline') or 'None'})" for t in tasks) or "None recorded"}
"""
        messages = [
            SystemMessage(content=EMAIL_SYSTEM_PROMPT),
            HumanMessage(content=prompt),
        ]
        response = self.llm.invoke(messages)
        try:
            return _parse_json_response(response.content)
        except (json.JSONDecodeError, ValueError):
            logger.exception("Failed to parse email JSON, returning fallback")
            return {"subject": f"Follow-up: {meeting_title}", "body": response.content}
