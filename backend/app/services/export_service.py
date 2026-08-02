"""
Exports transcripts/summaries to PDF, DOCX, Markdown, plain text, and JSON.
Each method returns raw bytes plus a suggested filename/content-type so the
API layer can stream them directly as a download.
"""
import json
from io import BytesIO

from docx import Document
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer


class ExportService:
    def export_pdf(self, title: str, sections: dict[str, str]) -> bytes:
        buffer = BytesIO()
        doc = SimpleDocTemplate(buffer, pagesize=letter)
        styles = getSampleStyleSheet()
        story = [Paragraph(title, styles["Title"]), Spacer(1, 16)]

        for heading, content in sections.items():
            story.append(Paragraph(heading, styles["Heading2"]))
            story.append(Spacer(1, 6))
            for line in content.split("\n"):
                if line.strip():
                    story.append(Paragraph(line, styles["BodyText"]))
            story.append(Spacer(1, 12))

        doc.build(story)
        return buffer.getvalue()

    def export_docx(self, title: str, sections: dict[str, str]) -> bytes:
        document = Document()
        document.add_heading(title, level=0)

        for heading, content in sections.items():
            document.add_heading(heading, level=1)
            for line in content.split("\n"):
                if line.strip():
                    document.add_paragraph(line)

        buffer = BytesIO()
        document.save(buffer)
        return buffer.getvalue()

    def export_markdown(self, title: str, sections: dict[str, str]) -> bytes:
        lines = [f"# {title}\n"]
        for heading, content in sections.items():
            lines.append(f"## {heading}\n")
            lines.append(f"{content}\n")
        return "\n".join(lines).encode("utf-8")

    def export_text(self, title: str, sections: dict[str, str]) -> bytes:
        lines = [title, "=" * len(title), ""]
        for heading, content in sections.items():
            lines.append(heading.upper())
            lines.append("-" * len(heading))
            lines.append(content)
            lines.append("")
        return "\n".join(lines).encode("utf-8")

    def export_json(self, title: str, sections: dict[str, str]) -> bytes:
        return json.dumps({"title": title, "sections": sections}, indent=2).encode("utf-8")

    def export(self, format: str, title: str, sections: dict[str, str]) -> tuple[bytes, str, str]:
        """Returns (bytes, filename, content_type)."""
        safe_title = "".join(c if c.isalnum() or c in " -_" else "" for c in title).strip().replace(" ", "_")

        exporters = {
            "pdf": (self.export_pdf, "application/pdf", "pdf"),
            "docx": (self.export_docx, "application/vnd.openxmlformats-officedocument.wordprocessingml.document", "docx"),
            "md": (self.export_markdown, "text/markdown", "md"),
            "txt": (self.export_text, "text/plain", "txt"),
            "json": (self.export_json, "application/json", "json"),
        }
        if format not in exporters:
            raise ValueError(f"Unsupported export format: {format}")

        fn, content_type, ext = exporters[format]
        return fn(title, sections), f"{safe_title}.{ext}", content_type
