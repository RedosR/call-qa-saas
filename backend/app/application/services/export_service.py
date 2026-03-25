import csv
import io

from openpyxl import Workbook
from reportlab.lib.pagesizes import A4
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen import canvas
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.entities import CallRecord


class ExportService:
    def __init__(self, db: Session) -> None:
        self.db = db

    def _rows(self) -> list[list[str]]:
        calls = self.db.execute(select(CallRecord).order_by(CallRecord.call_datetime.desc())).scalars().all()
        rows = [["Дата", "Менеджер", "Длительность", "Статус", "Итоговая оценка", "Ручная проверка"]]
        for c in calls:
            rows.append(
                [
                    c.call_datetime.strftime("%d.%m.%Y %H:%M"),
                    c.manager.full_name if c.manager else "-",
                    str(c.duration_sec),
                    c.status_message_ru,
                    str(c.overall_score or ""),
                    "Да" if c.needs_manual_review else "Нет",
                ]
            )
        return rows

    def export_csv(self) -> bytes:
        output = io.StringIO()
        writer = csv.writer(output, delimiter=";")
        writer.writerows(self._rows())
        return output.getvalue().encode("utf-8-sig")

    def export_xlsx(self) -> bytes:
        wb = Workbook()
        ws = wb.active
        ws.title = "Звонки"
        for row in self._rows():
            ws.append(row)
        buff = io.BytesIO()
        wb.save(buff)
        return buff.getvalue()

    def export_pdf(self) -> bytes:
        buff = io.BytesIO()
        doc = canvas.Canvas(buff, pagesize=A4)
        # demo implementation: ожидается, что в контейнер добавлен DejaVuSans.ttf
        try:
            pdfmetrics.registerFont(TTFont("DejaVu", "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"))
            doc.setFont("DejaVu", 11)
        except Exception:
            doc.setFont("Helvetica", 10)
        y = 800
        doc.drawString(40, y, "Отчёт по звонкам")
        y -= 25
        for row in self._rows()[1:20]:
            line = " | ".join(row[:5])
            doc.drawString(40, y, line[:120])
            y -= 18
        doc.showPage()
        doc.save()
        return buff.getvalue()
