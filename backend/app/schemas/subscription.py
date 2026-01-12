from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime
from decimal import Decimal


class SubscriptionPlanBase(BaseModel):
    name: str
    description: Optional[str] = None
    amount: Decimal
    currency: str = "usd"
    interval: str  # "month" or "year"
    max_users: Optional[int] = None
    max_projects: Optional[int] = None
    features: Optional[str] = None


class SubscriptionPlanResponse(SubscriptionPlanBase):
    id: int
    stripe_price_id: str
    stripe_product_id: str
    is_active: bool
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True


class UserSubscriptionResponse(BaseModel):
    id: int
    plan_id: int
    stripe_subscription_id: str
    status: str
    current_period_start: Optional[datetime] = None
    current_period_end: Optional[datetime] = None
    cancel_at_period_end: bool
    canceled_at: Optional[datetime] = None
    created_at: datetime
    updated_at: datetime
    plan: SubscriptionPlanResponse
    
    class Config:
        from_attributes = True


class CreateSubscriptionRequest(BaseModel):
    price_id: str


class CreateSubscriptionResponse(BaseModel):
    subscription_id: str
    client_secret: Optional[str] = None
    status: str


class PaymentResponse(BaseModel):
    id: int
    amount: Decimal
    currency: str
    status: str
    payment_method: Optional[str] = None
    description: Optional[str] = None
    failure_reason: Optional[str] = None
    created_at: datetime
    processed_at: Optional[datetime] = None
    
    class Config:
        from_attributes = True


class CreatePaymentIntentRequest(BaseModel):
    amount: int = Field(..., description="Amount in cents")
    currency: str = "usd"


class CreatePaymentIntentResponse(BaseModel):
    payment_intent_id: str
    client_secret: str
    amount: int
    currency: str


class WebhookEventData(BaseModel):
    """Base webhook event data structure."""
    id: str
    object: str
    type: str
    data: dict


class CancelSubscriptionResponse(BaseModel):
    success: bool
    message: str
    subscription_id: Optional[str] = None