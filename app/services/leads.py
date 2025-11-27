from sqlmodel import Session, select
from app.models import User, Lead
from app.telegram.parsing import parse_lead_note
from app.services.ai_enrichment import enrich_lead_with_ai
from datetime import datetime
import csv
import io

def create_lead_from_forward_and_note(
    session: Session,
    owner_user: User,
    forwarded_message,   # python-telegram-bot Message object (or dict mock)
    note_text: str
) -> Lead:
    # 1. Extract message text
    # Depending on message type, text might be in text or caption
    msg_text = forwarded_message.text or forwarded_message.caption or ""
    
    # 2. Deterministic Parsing
    parsed = parse_lead_note(note_text, msg_text)
    
    # 3. AI Enrichment
    parsed = enrich_lead_with_ai(msg_text, note_text, parsed)
    
    # 4. Extract Telegram Metadata from forwarded message
    # forwarded_message is the message object sent BY the user (the forward itself)
    # But wait, the forward info is inside `forward_from`, `forward_from_chat` etc.
    # Actually, if the user FORWARDS a message to the bot, the message object received by the bot
    # contains `forward_date`, `forward_from` etc.
    
    # However, sometimes users just copy-paste or forward.
    # Assuming true forward:
    from_user = forwarded_message.forward_from
    from_chat = forwarded_message.forward_from_chat
    
    from_tg_user_id = from_user.id if from_user else None
    from_username = from_user.username if from_user else None
    from_name = from_user.full_name if from_user else None
    
    if not from_name and from_chat:
        from_name = from_chat.title or from_chat.username
    
    # 5. Create Lead
    lead = Lead(
        owner_id=owner_user.id,
        tg_chat_id=forwarded_message.chat_id, # Chat where the forward happened (User <-> Bot)
        tg_chat_title="Private",
        tg_message_id=forwarded_message.message_id,
        
        from_tg_user_id=from_tg_user_id,
        from_username=from_username,
        from_name=from_name,
        message_text=msg_text,
        
        company=parsed.company,
        contact_handles=", ".join(parsed.contact_handles) if parsed.contact_handles else None,
        where_met=parsed.where_met,
        collab_idea=parsed.collab_idea,
        relationship_role=parsed.relationship_role,
        
        note=note_text,
        tags=",".join(parsed.tags) if parsed.tags else None,
        
        # Defaults
        pipeline_stage="idea",
        priority="med"
    )
    
    session.add(lead)
    session.commit()
    session.refresh(lead)
    return lead

def get_leads_csv(session: Session, owner_tg_user_id: int) -> str:
    # Find user first
    user = session.exec(select(User).where(User.tg_user_id == owner_tg_user_id)).first()
    if not user:
        return ""
        
    leads = session.exec(select(Lead).where(Lead.owner_id == user.id)).all()
    
    output = io.StringIO()
    writer = csv.writer(output)
    
    headers = [
        "id", "owner_tg_user_id", "tg_chat_id", "tg_message_id", 
        "from_username", "from_name", "message_text",
        "company", "contact_handles", "where_met", "collab_idea", 
        "relationship_role", "note", "tags", "pipeline_stage", 
        "priority", "created_at"
    ]
    writer.writerow(headers)
    
    for lead in leads:
        writer.writerow([
            lead.id, user.tg_user_id, lead.tg_chat_id, lead.tg_message_id,
            lead.from_username, lead.from_name, lead.message_text,
            lead.company, lead.contact_handles, lead.where_met, lead.collab_idea,
            lead.relationship_role, lead.note, lead.tags, lead.pipeline_stage,
            lead.priority, lead.created_at
        ])
        
    return output.getvalue()

