"""
Subscription tier enforcement middleware and utilities.
Checks user subscription status and enforces tier limits.
"""
import logging
from typing import Optional
from fastapi import Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.models.user import User
from app.models.subscription import SubscriptionPlan, UserSubscription
from app.middleware.auth import get_current_user

logger = logging.getLogger(__name__)


def get_user_subscription(user: User, db: Session) -> Optional[UserSubscription]:
    """
    Get user's active subscription.
    Returns None if no active subscription.
    """
    return db.query(UserSubscription).filter(
        UserSubscription.user_id == user.id,
        UserSubscription.status.in_(["active", "trialing"])
    ).first()


def get_subscription_limits(user: User, db: Session) -> dict:
    """
    Get the subscription limits for a user based on their active subscription.
    Returns limits dict with max_items and max_projects.
    Free tier has no access to create resources.

    Customize the returned limits based on your application's needs.
    """
    subscription = get_user_subscription(user, db)

    if not subscription:
        # Free tier - no resource creation allowed
        return {
            "tier": "free",
            "max_items": 0,
            "max_projects": 0,
            "has_premium_features": False,
            "has_analytics": False
        }

    plan = subscription.plan
    tier_name = plan.name.lower()

    return {
        "tier": tier_name,
        "max_items": plan.max_users,  # null = unlimited
        "max_projects": plan.max_projects,  # null = unlimited
        "has_premium_features": True,  # All paid tiers have premium features
        "has_analytics": tier_name in ["pro", "enterprise"]
    }


def check_subscription_active(user: User, db: Session) -> None:
    """
    Verify user has an active subscription.
    Raises 403 if no active subscription.
    """
    subscription = get_user_subscription(user, db)
    if not subscription:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Active subscription required. Please subscribe to a plan.",
            headers={"X-Upgrade-Required": "true"}
        )


def check_item_limit(user: User, db: Session, current_count: int) -> None:
    """
    Verify user can create another item within their tier limit.
    Raises 403 if at or over limit.

    Args:
        user: The current user
        db: Database session
        current_count: Current number of items the user has
    """
    limits = get_subscription_limits(user, db)

    # Free tier can't create items
    if limits["tier"] == "free":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Active subscription required to add items.",
            headers={"X-Upgrade-Required": "true"}
        )

    # Check limit (None = unlimited)
    if limits["max_items"] is not None:
        if current_count >= limits["max_items"]:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"Item limit reached ({limits['max_items']} items). Upgrade your plan to add more.",
                headers={"X-Upgrade-Required": "true"}
            )


def check_project_limit(user: User, db: Session, current_count: int) -> None:
    """
    Verify user can create another project within their tier limit.
    Raises 403 if at or over limit.

    Args:
        user: The current user
        db: Database session
        current_count: Current number of projects the user has
    """
    limits = get_subscription_limits(user, db)

    # Free tier can't create projects
    if limits["tier"] == "free":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Active subscription required to create projects.",
            headers={"X-Upgrade-Required": "true"}
        )

    # Check limit (None = unlimited)
    if limits["max_projects"] is not None:
        if current_count >= limits["max_projects"]:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"Project limit reached ({limits['max_projects']} projects). Upgrade your plan to create more.",
                headers={"X-Upgrade-Required": "true"}
            )


def require_subscription(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
) -> User:
    """
    FastAPI dependency that requires an active subscription.
    Use in endpoint signature: current_user: User = Depends(require_subscription)
    """
    check_subscription_active(current_user, db)
    return current_user


def get_tier_from_plan_name(plan_name: str) -> str:
    """Convert plan name to tier string for User.subscription_tier field."""
    name_lower = plan_name.lower()
    if "enterprise" in name_lower:
        return "enterprise"
    elif "pro" in name_lower:
        return "pro"
    elif "basic" in name_lower:
        return "basic"
    return "free"


def sync_user_subscription_tier(user_id: int, db: Session, tier: str = None) -> None:
    """
    Sync user's subscription_tier field based on their active subscription.
    Called by webhook handlers when subscription status changes.
    """
    from app.models.user import User

    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        logger.warning(f"User {user_id} not found for tier sync")
        return

    if tier:
        # Explicit tier provided (e.g., on cancellation)
        user.subscription_tier = tier
    else:
        # Determine tier from active subscription
        subscription = get_user_subscription(user, db)
        if subscription:
            user.subscription_tier = get_tier_from_plan_name(subscription.plan.name)
        else:
            user.subscription_tier = "free"

    db.commit()
    logger.info(f"User {user_id} subscription tier synced to: {user.subscription_tier}")
