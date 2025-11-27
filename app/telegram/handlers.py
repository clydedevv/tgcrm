import asyncio
import logging
from telegram import Update
from telegram.ext import ContextTypes
from sqlmodel import Session
from app.db import engine
from app.services.users import get_or_create_user
from app.services.leads import create_lead_from_forward_and_note, get_leads_csv
from app.models import User

logger = logging.getLogger(__name__)

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    tg_user = update.effective_user
    if not tg_user:
        return

    # Sync DB op in thread
    await asyncio.to_thread(_ensure_user, tg_user)

    await update.message.reply_text(
        "👋 Hi! I'm your personal CRM spine.\n\n"
        "1. **Forward** me a message from any chat.\n"
        "2. I'll ask for a **lead line** (note).\n"
        "3. Reply with details like 'company / role: founder / #tag'.\n\n"
        "Use /export to get your leads as CSV.",
        parse_mode="Markdown"
    )

def _ensure_user(tg_user):
    with Session(engine) as session:
        get_or_create_user(
            session, 
            tg_user.id, 
            tg_user.username, 
            tg_user.first_name, 
            tg_user.last_name
        )

async def export_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    
    # Run CSV generation in thread
    csv_data = await asyncio.to_thread(_get_csv_data, user_id)
    
    if not csv_data:
        await update.message.reply_text("You have no leads to export.")
        return
        
    from datetime import datetime
    date_str = datetime.now().strftime("%Y-%m-%d")
    filename = f"crm_export_{date_str}.csv"
    
    await update.message.reply_document(
        document=csv_data.encode("utf-8"),
        filename=filename,
        caption="Here is your leads export."
    )

def _get_csv_data(user_id: int) -> str:
    with Session(engine) as session:
        return get_leads_csv(session, user_id)

async def handle_forward(update: Update, context: ContextTypes.DEFAULT_TYPE):
    # Store the forwarded message in user_data context
    # We store the message object itself (picklable)
    context.user_data["pending_lead_msg"] = update.message
    
    await update.message.reply_text(
        "Got it. Reply with a lead line (or 'skip'). Example:\n\n"
        "`Outerscope / @adithyak @companytg / met: Devconnect HK / role: founder #bd`",
        parse_mode="Markdown"
    )

async def handle_reply(update: Update, context: ContextTypes.DEFAULT_TYPE):
    pending_msg = context.user_data.get("pending_lead_msg")
    if not pending_msg:
        # Not a reply to a flow, maybe just random text
        # We can ignore or guide.
        # Let's ignore to be less annoying, or guide if it looks like a command.
        return

    text = update.message.text
    tg_user = update.effective_user
    
    if text.lower().strip() == "skip":
        note = ""
    else:
        note = text

    # Process in thread
    try:
        lead_id, company = await asyncio.to_thread(
            _process_lead, tg_user, pending_msg, note
        )
        
        msg = f"✅ Saved lead #{lead_id}"
        if company:
            msg += f" for **{company}**"
        msg += "."
        
        await update.message.reply_text(msg, parse_mode="Markdown")
    except Exception as e:
        logger.error(f"Error saving lead: {e}", exc_info=True)
        await update.message.reply_text("❌ Error saving lead. Please try forwarding again.")
    
    # Clear state
    if "pending_lead_msg" in context.user_data:
        del context.user_data["pending_lead_msg"]

def _process_lead(tg_user, pending_msg, note):
    with Session(engine) as session:
        # Ensure user exists (just in case)
        user = get_or_create_user(
            session, 
            tg_user.id, 
            tg_user.username, 
            tg_user.first_name, 
            tg_user.last_name
        )
        
        lead = create_lead_from_forward_and_note(
            session,
            user,
            pending_msg,
            note
        )
        return lead.id, lead.company

