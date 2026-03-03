from __future__ import annotations

from datetime import datetime

from django.http import HttpResponse


def hours_from_minutes(minutes: int) -> float:
    return round((minutes or 0) / 60.0, 2)


def _pdf_escape(text: str) -> str:
    return text.replace("\\", "\\\\").replace("(", "\\(").replace(")", "\\)")


def build_simple_pdf(lines: list[str], title: str = "Study Report") -> bytes:
    clean_lines = [title, f"Generated on: {datetime.now().strftime('%Y-%m-%d %H:%M')}", ""]
    clean_lines.extend(lines)
    clean_lines = clean_lines[:42]

    stream_lines = ["BT", "/F1 12 Tf", "50 790 Td"]
    for i, line in enumerate(clean_lines):
        if i > 0:
            stream_lines.append("0 -16 Td")
        stream_lines.append(f"({_pdf_escape(str(line))}) Tj")
    stream_lines.append("ET")

    stream = "\n".join(stream_lines).encode("latin-1", errors="replace")

    objects = [
        b"1 0 obj\n<< /Type /Catalog /Pages 2 0 R >>\nendobj\n",
        b"2 0 obj\n<< /Type /Pages /Kids [3 0 R] /Count 1 >>\nendobj\n",
        b"3 0 obj\n<< /Type /Page /Parent 2 0 R /MediaBox [0 0 595 842] /Resources << /Font << /F1 4 0 R >> >> /Contents 5 0 R >>\nendobj\n",
        b"4 0 obj\n<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>\nendobj\n",
        f"5 0 obj\n<< /Length {len(stream)} >>\nstream\n".encode("latin-1") + stream + b"\nendstream\nendobj\n",
    ]

    pdf = b"%PDF-1.4\n"
    offsets = [0]
    for obj in objects:
        offsets.append(len(pdf))
        pdf += obj

    xref_start = len(pdf)
    pdf += f"xref\n0 {len(objects) + 1}\n".encode("latin-1")
    pdf += b"0000000000 65535 f \n"
    for offset in offsets[1:]:
        pdf += f"{offset:010d} 00000 n \n".encode("latin-1")

    trailer = f"trailer\n<< /Size {len(objects) + 1} /Root 1 0 R >>\nstartxref\n{xref_start}\n%%EOF"
    pdf += trailer.encode("latin-1")
    return pdf


def pdf_response(lines: list[str], filename: str = "study_report.pdf", title: str = "Study Report") -> HttpResponse:
    content = build_simple_pdf(lines=lines, title=title)
    response = HttpResponse(content, content_type="application/pdf")
    response["Content-Disposition"] = f'attachment; filename="{filename}"'
    return response
