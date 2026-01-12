from fastapi import APIRouter, Depends, HTTPException, status, Request
from sqlalchemy.orm import Session
from typing import List
from app.core.database import get_db
from app.core.stripe_client import StripeClient
from app.crud.user import update_user_stripe_info
from app.schemas.subscription import (
    SubscriptionPlanResponse, 
    CreateSubscriptionRequest, 
    CreateSubscriptionResponse,
    CreatePaymentIntentRequest,
    CreatePaymentIntentResponse,
    CancelSubscriptionResponse,
    UserSubscriptionResponse,
    PaymentResponse
)
from app.middleware.auth import get_current_user
from app.middleware.subscription import (
    sync_user_subscription_tier, get_tier_from_plan_name,
    get_subscription_limits
)
from app.models.user import User
from app.models.subscription import SubscriptionPlan, UserSubscription, Payment

router = APIRouter()


@router.get("/plans", response_model=List[SubscriptionPlanResponse])
def get_subscription_plans(db: Session = Depends(get_db)):
    """Get all active subscription plans."""
    plans = db.query(SubscriptionPlan).filter(SubscriptionPlan.is_active == True).all()
    return plans


@router.post("/subscribe", response_model=CreateSubscriptionResponse)
def create_subscription(
    request: CreateSubscriptionRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Create a new subscription for the current user."""
    
    # Create Stripe customer if not exists
    if not current_user.stripe_customer_id:
        stripe_customer = StripeClient.create_customer(
            email=current_user.email,
            name=current_user.name,
            business_name=current_user.business_name
        )
        if not stripe_customer:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Failed to create customer"
            )
        
        # Update user with Stripe customer ID
        update_user_stripe_info(db, current_user.id, stripe_customer["id"])
        current_user.stripe_customer_id = stripe_customer["id"]
    
    # Create subscription
    subscription = StripeClient.create_subscription(
        customer_id=current_user.stripe_customer_id,
        price_id=request.price_id
    )
    
    if not subscription:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Failed to create subscription"
        )
    
    # Get the plan from the database
    plan = db.query(SubscriptionPlan).filter(
        SubscriptionPlan.stripe_price_id == request.price_id
    ).first()
    
    if plan:
        # Create user subscription record
        user_subscription = UserSubscription(
            user_id=current_user.id,
            plan_id=plan.id,
            stripe_subscription_id=subscription["id"],
            stripe_customer_id=current_user.stripe_customer_id,
            status=subscription["status"],
            current_period_start=subscription.get("current_period_start"),
            current_period_end=subscription.get("current_period_end")
        )
        db.add(user_subscription)

        # Update user's subscription tier
        current_user.subscription_tier = get_tier_from_plan_name(plan.name)
        db.commit()

    return CreateSubscriptionResponse(
        subscription_id=subscription["id"],
        client_secret=subscription["latest_invoice"]["payment_intent"]["client_secret"],
        status=subscription["status"]
    )


@router.post("/cancel-subscription", response_model=CancelSubscriptionResponse)
def cancel_subscription(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Cancel the user's current subscription."""
    
    # Get user's active subscription
    user_subscription = db.query(UserSubscription).filter(
        UserSubscription.user_id == current_user.id,
        UserSubscription.status == "active"
    ).first()
    
    if not user_subscription:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="No active subscription found"
        )
    
    # Cancel in Stripe
    canceled_subscription = StripeClient.cancel_subscription(user_subscription.stripe_subscription_id)
    
    if not canceled_subscription:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Failed to cancel subscription"
        )
    
    # Update local record
    user_subscription.status = "canceled"
    user_subscription.canceled_at = canceled_subscription.get("canceled_at")

    # Revert user to free tier
    current_user.subscription_tier = "free"
    db.commit()

    return CancelSubscriptionResponse(
        success=True,
        message="Subscription canceled successfully",
        subscription_id=user_subscription.stripe_subscription_id
    )


@router.post("/create-payment-intent", response_model=CreatePaymentIntentResponse)
def create_payment_intent(
    request: CreatePaymentIntentRequest,
    current_user: User = Depends(get_current_user)
):
    """Create a payment intent for one-time payments."""
    
    payment_intent = StripeClient.create_payment_intent(
        amount=request.amount,
        currency=request.currency,
        customer_id=current_user.stripe_customer_id
    )
    
    if not payment_intent:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Failed to create payment intent"
        )
    
    return CreatePaymentIntentResponse(
        payment_intent_id=payment_intent["id"],
        client_secret=payment_intent["client_secret"],
        amount=payment_intent["amount"],
        currency=payment_intent["currency"]
    )


@router.get("/my-subscription", response_model=UserSubscriptionResponse)
def get_my_subscription(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get current user's active subscription."""
    
    subscription = db.query(UserSubscription).filter(
        UserSubscription.user_id == current_user.id,
        UserSubscription.status.in_(["active", "past_due", "trialing"])
    ).first()
    
    if not subscription:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="No active subscription found"
        )
    
    return subscription


@router.get("/my-payments", response_model=List[PaymentResponse])
def get_my_payments(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get current user's payment history."""

    payments = db.query(Payment).filter(Payment.user_id == current_user.id).all()
    return payments


@router.get("/usage")
def get_subscription_usage(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get current user's subscription usage and limits."""
    limits = get_subscription_limits(current_user, db)

    # TODO: Implement actual usage counting based on your domain models
    # Example: Count projects, items, or other resources for the user

    return {
        "tier": limits["tier"],
        "limits": {
            "items": limits["max_items"],
            "projects": limits["max_projects"]
        },
        "usage": {
            "items": 0,  # Replace with actual count
            "projects": 0  # Replace with actual count
        },
        "features": {
            "premium_features": limits["has_premium_features"],
            "analytics": limits["has_analytics"]
        }
    }


@router.post("/webhook")
async def stripe_webhook(request: Request, db: Session = Depends(get_db)):
    """Handle Stripe webhook events."""
    
    payload = await request.body()
    sig_header = request.headers.get("stripe-signature")
    
    if not sig_header:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Missing signature header"
        )
    
    event = StripeClient.construct_webhook_event(payload, sig_header)
    
    if not event:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid webhook signature"
        )
    
    # Handle different event types
    if event["type"] == "invoice.payment_succeeded":
        # Handle successful payment
        invoice = event["data"]["object"]
        subscription_id = invoice["subscription"]

        # Update subscription status
        user_subscription = db.query(UserSubscription).filter(
            UserSubscription.stripe_subscription_id == subscription_id
        ).first()

        if user_subscription:
            user_subscription.status = "active"
            db.commit()
            # Sync user's subscription tier based on their plan
            sync_user_subscription_tier(user_subscription.user_id, db)

    elif event["type"] == "invoice.payment_failed":
        # Handle failed payment
        invoice = event["data"]["object"]
        subscription_id = invoice["subscription"]

        # Update subscription status
        user_subscription = db.query(UserSubscription).filter(
            UserSubscription.stripe_subscription_id == subscription_id
        ).first()

        if user_subscription:
            user_subscription.status = "past_due"
            db.commit()

    elif event["type"] == "customer.subscription.deleted":
        # Handle subscription cancellation
        subscription = event["data"]["object"]

        user_subscription = db.query(UserSubscription).filter(
            UserSubscription.stripe_subscription_id == subscription["id"]
        ).first()

        if user_subscription:
            user_subscription.status = "canceled"
            db.commit()
            # Revert user to free tier
            sync_user_subscription_tier(user_subscription.user_id, db, tier="free")

    return {"status": "success"}