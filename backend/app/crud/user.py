from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError
from typing import Optional
from datetime import datetime, timedelta, timezone
import secrets
from app.models.user import User
from app.schemas.user import UserCreate, UserUpdate
from app.core.security import get_password_hash, verify_password


def get_user(db: Session, user_id: int) -> Optional[User]:
    """Get user by ID."""
    return db.query(User).filter(User.id == user_id).first()


def get_user_by_email(db: Session, email: str) -> Optional[User]:
    """Get user by email address."""
    return db.query(User).filter(User.email == email).first()


def create_user(db: Session, user: UserCreate) -> Optional[User]:
    """
    Create a new user with hashed password.
    Returns None if email already exists.
    """
    try:
        hashed_password = get_password_hash(user.password)
        db_user = User(
            name=user.name,
            email=user.email,
            business_name=user.business_name,
            hashed_password=hashed_password,
            subscription_tier="free"
        )
        db.add(db_user)
        db.commit()
        db.refresh(db_user)
        return db_user
    except IntegrityError:
        db.rollback()
        return None


def authenticate_user(db: Session, email: str, password: str) -> Optional[User]:
    """
    Authenticate user with email and password.
    Returns user if credentials are valid, None otherwise.
    """
    user = get_user_by_email(db, email)
    if not user:
        return None
    if not verify_password(password, user.hashed_password):
        return None
    if not user.is_active:
        return None
    return user


def update_user(db: Session, user_id: int, user_update: UserUpdate) -> Optional[User]:
    """Update user information."""
    db_user = get_user(db, user_id)
    if not db_user:
        return None
    
    update_data = user_update.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(db_user, field, value)
    
    db.commit()
    db.refresh(db_user)
    return db_user


def update_user_stripe_info(db: Session, user_id: int, stripe_customer_id: str, stripe_subscription_id: Optional[str] = None) -> Optional[User]:
    """Update user's Stripe information."""
    db_user = get_user(db, user_id)
    if not db_user:
        return None
    
    db_user.stripe_customer_id = stripe_customer_id
    if stripe_subscription_id:
        db_user.stripe_subscription_id = stripe_subscription_id
    
    db.commit()
    db.refresh(db_user)
    return db_user


def create_password_reset_token(db: Session, email: str) -> Optional[str]:
    """Create a password reset token for user."""
    user = get_user_by_email(db, email)
    if not user:
        return None
    
    token = secrets.token_urlsafe(32)
    user.reset_token = token
    user.reset_token_expires = datetime.now(timezone.utc) + timedelta(hours=1)
    
    db.commit()
    return token


def verify_reset_token(db: Session, token: str) -> Optional[User]:
    """Verify password reset token and return user if valid."""
    user = db.query(User).filter(User.reset_token == token).first()
    if not user:
        return None
    
    if not user.reset_token_expires or user.reset_token_expires < datetime.now(timezone.utc):
        return None
    
    return user


def reset_password(db: Session, token: str, new_password: str) -> bool:
    """Reset user password using token."""
    user = verify_reset_token(db, token)
    if not user:
        return False
    
    user.hashed_password = get_password_hash(new_password)
    user.reset_token = None
    user.reset_token_expires = None
    
    db.commit()
    return True


def delete_user(db: Session, user_id: int) -> bool:
    """Soft delete user account."""
    user = get_user(db, user_id)
    if not user:
        return False
    
    user.is_active = False
    user.email = f"deleted_{user.id}_{user.email}"
    
    db.commit()
    return True