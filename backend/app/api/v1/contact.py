from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session
from typing import Optional
from app.core.database import get_db
from app.middleware.auth import get_optional_current_user
from app.models.user import User
from app.models.contact import ContactMessage
from app.schemas.contact import ContactCreate
from app.schemas.user import MessageResponse

router = APIRouter()


@router.post("", response_model=MessageResponse, status_code=status.HTTP_201_CREATED)
def create_contact_message(
    contact: ContactCreate,
    db: Session = Depends(get_db),
    current_user: Optional[User] = Depends(get_optional_current_user)
):
    db_message = ContactMessage(
        name=contact.name,
        email=contact.email,
        subject=contact.subject,
        message=contact.message,
        user_id=current_user.id if current_user else None
    )
    db.add(db_message)
    db.commit()
    
    return {"message": "Your message has been sent successfully"}
