from fastapi import APIRouter, Depends
from fastapi.responses import Response
from sqlalchemy.orm import Session

from app.api.deps.auth import get_current_user
from app.application.services.export_service import ExportService
from app.infrastructure.db.session import get_db

router = APIRouter()


@router.get("/csv", summary="Экспорт в CSV")
def export_csv(db: Session = Depends(get_db), _=Depends(get_current_user)):
    data = ExportService(db).export_csv()
    return Response(
        content=data,
        media_type="text/csv; charset=utf-8",
        headers={"Content-Disposition": 'attachment; filename="otchet-zvonki.csv"'},
    )


@router.get("/xlsx", summary="Экспорт в XLSX")
def export_xlsx(db: Session = Depends(get_db), _=Depends(get_current_user)):
    data = ExportService(db).export_xlsx()
    return Response(
        content=data,
        media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        headers={"Content-Disposition": 'attachment; filename="otchet-zvonki.xlsx"'},
    )


@router.get("/pdf", summary="Экспорт в PDF")
def export_pdf(db: Session = Depends(get_db), _=Depends(get_current_user)):
    data = ExportService(db).export_pdf()
    return Response(
        content=data,
        media_type="application/pdf",
        headers={"Content-Disposition": 'attachment; filename="otchet-zvonki.pdf"'},
    )
