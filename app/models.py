from typing import Optional
from datetime import datetime, date
from sqlmodel import Field, SQLModel, Relationship

class User(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    tg_user_id: int = Field(unique=True, index=True)
    username: Optional[str] = None
    first_name: Optional[str] = None
    last_name: Optional[str] = None
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)

    leads: list["Lead"] = Relationship(back_populates="owner")


class Lead(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    owner_id: int = Field(foreign_key="user.id")
    
    # Telegram metadata for the anchor message
    tg_chat_id: int
    tg_chat_title: Optional[str] = None
    tg_message_id: int
    from_tg_user_id: Optional[int] = None
    from_username: Optional[str] = None
    from_name: Optional[str] = None
    message_text: str = Field(default="")

    # Structured CRM-esque fields
    company: Optional[str] = None
    contact_handles: Optional[str] = None # stored as simple text "tg:@foo, email:..."
    where_met: Optional[str] = None
    collab_idea: Optional[str] = None
    relationship_role: Optional[str] = None

    # Generic metadata
    note: Optional[str] = None
    tags: Optional[str] = None # comma-separated
    pipeline_stage: Optional[str] = Field(default="idea")
    priority: Optional[str] = Field(default="med")
    next_action_date: Optional[date] = None

    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)

    owner: Optional[User] = Relationship(back_populates="leads")

