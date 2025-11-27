from sqlmodel import Session, select
from app.models import User
from datetime import datetime

def get_or_create_user(
    session: Session,
    tg_user_id: int,
    username: str | None = None,
    first_name: str | None = None,
    last_name: str | None = None
) -> User:
    statement = select(User).where(User.tg_user_id == tg_user_id)
    user = session.exec(statement).first()
    
    if not user:
        user = User(
            tg_user_id=tg_user_id,
            username=username,
            first_name=first_name,
            last_name=last_name
        )
        session.add(user)
        session.commit()
        session.refresh(user)
    else:
        # Update basic info if changed
        changed = False
        if username and user.username != username:
            user.username = username
            changed = True
        if first_name and user.first_name != first_name:
            user.first_name = first_name
            changed = True
        if last_name and user.last_name != last_name:
            user.last_name = last_name
            changed = True
        
        if changed:
            user.updated_at = datetime.utcnow()
            session.add(user)
            session.commit()
            session.refresh(user)
            
    return user

