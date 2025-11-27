from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import StreamingResponse
from sqlmodel import Session
from app.db import get_session
from app.services.leads import get_leads_csv
import io

router = APIRouter()

@router.get("/export")
def export_leads(
    owner_tg_user_id: int,
    session: Session = Depends(get_session)
):
    csv_content = get_leads_csv(session, owner_tg_user_id)
    if not csv_content:
        # Could mean no user or no leads, but let's just return empty CSV with headers 
        # or 404 if strict. Let's return 404 if user not found implies "not authorized" logic
        # but here simple logic:
        raise HTTPException(status_code=404, detail="User not found or no leads")
    
    response = StreamingResponse(
        iter([csv_content]),
        media_type="text/csv"
    )
    response.headers["Content-Disposition"] = "attachment; filename=export.csv"
    return response

