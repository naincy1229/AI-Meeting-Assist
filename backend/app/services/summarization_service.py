"""
Generates all summary artifacts (executive/detailed/bullet/one-line summaries,
decisions, discussion points, risks, topics, sentiment) and structured action
items from a transcript, using a single structured-JSON LLM call per concern
to keep prompts focused and outputs reliably parseable.
"""
import json
import logging

from langchain_core.messages import HumanMessage, SystemMessage

from app.services.llm_service import get_llm

logger = logging.getLogger(__name__)

SUMMARY_SYSTEM_PROMPT = """You are an expert meeting analyst. You will be given a meeting \
transcript. Respond ONLY with valid JSON (no markdown fences, no preamble) matching exactly \
this schema:
{
  "one_line_summary": string,
  "executive_summary": string (2-3 sentences, for leadership),
  "detailed_summary": string (comprehensive, multiple paragraphs),
  "bullet_summary": [string, ...] (5-10 concise bullets),
  "key_decisions": [string, ...],
  "key_discussion_points": [string, ...],
  "risks": [string, ...],
  "important_topics": [string, ...],
  "sentiment": {"overall": "positive"|"neutral"|"negative", "score": number between -1 and 1, "breakdown": string}
}"""

ACTION_ITEMS_SYSTEM_PROMPT = """You are an expert at extracting action items from meeting \
transcripts. Respond ONLY with valid JSON (no markdown fences) as a list matching exactly:
[
  {
    "title": string,
    "description": string,
    "owner_name": string or null,
    "priority": "low"|"medium"|"high"|"urgent",
    "deadline": "YYYY-MM-DD" or null
  }
]
If no clear owner or deadline is mentioned, use null. Only include genuine actionable tasks."""


def _parse_json_response(raw: str):
    cleaned = raw.strip()
    if cleaned.startswith("```"):
        cleaned = cleaned.strip("`")
        if cleaned.lower().startswith("json"):
            cleaned = cleaned[4:]
    return json.loads(cleaned.strip())


class SummarizationService:
    def __init__(self):
        self.llm = get_llm(temperature=0.2)

    def generate_summary(self, transcript_text: str) -> dict:
        messages = [
            SystemMessage(content=SUMMARY_SYSTEM_PROMPT),
            HumanMessage(content=f"Transcript:\n\n{transcript_text[:60000]}"),
        ]
        response = self.llm.invoke(messages)
        try:
            return _parse_json_response(response.content)
        except (json.JSONDecodeError, ValueError):
            logger.exception("Failed to parse summary JSON, returning fallback")
            return {
                "one_line_summary": "Summary generation failed to parse.",
                "executive_summary": response.content[:500],
                "detailed_summary": response.content,
                "bullet_summary": [],
                "key_decisions": [],
                "key_discussion_points": [],
                "risks": [],
                "important_topics": [],
                "sentiment": None,
            }

    def extract_action_items(self, transcript_text: str) -> list[dict]:
        messages = [
            SystemMessage(content=ACTION_ITEMS_SYSTEM_PROMPT),
            HumanMessage(content=f"Transcript:\n\n{transcript_text[:60000]}"),
        ]
        response = self.llm.invoke(messages)
        try:
            items = _parse_json_response(response.content)
            return items if isinstance(items, list) else []
        except (json.JSONDecodeError, ValueError):
            logger.exception("Failed to parse action items JSON")
            return []
