import logging
import stripe
from typing import Optional, Dict, Any, List
from app.core.config import settings

logger = logging.getLogger(__name__)

stripe.api_key = settings.STRIPE_SECRET_KEY


class StripeClient:
    """Stripe API client wrapper with error handling."""
    
    @staticmethod
    def create_customer(email: str, name: str, business_name: str) -> Optional[Dict[str, Any]]:
        """
        Create a new Stripe customer.
        Returns customer data or None if creation fails.
        """
        try:
            customer = stripe.Customer.create(
                email=email,
                name=name,
                metadata={
                    "business_name": business_name
                }
            )
            return customer
        except stripe.error.StripeError as e:
            logger.error(f"Stripe customer creation error: {e}")
            return None
    
    @staticmethod
    def get_customer(customer_id: str) -> Optional[Dict[str, Any]]:
        """Get customer by Stripe customer ID."""
        try:
            customer = stripe.Customer.retrieve(customer_id)
            return customer
        except stripe.error.StripeError as e:
            logger.error(f"Stripe customer retrieval error: {e}")
            return None
    
    @staticmethod
    def create_subscription(customer_id: str, price_id: str) -> Optional[Dict[str, Any]]:
        """
        Create a subscription for a customer.
        Returns subscription data or None if creation fails.
        """
        try:
            subscription = stripe.Subscription.create(
                customer=customer_id,
                items=[{"price": price_id}],
                payment_behavior="default_incomplete",
                payment_settings={"save_default_payment_method": "on_subscription"},
                expand=["latest_invoice.payment_intent"]
            )
            return subscription
        except stripe.error.StripeError as e:
            logger.error(f"Stripe subscription creation error: {e}")
            return None
    
    @staticmethod
    def cancel_subscription(subscription_id: str) -> Optional[Dict[str, Any]]:
        """Cancel a subscription."""
        try:
            subscription = stripe.Subscription.delete(subscription_id)
            return subscription
        except stripe.error.StripeError as e:
            logger.error(f"Stripe subscription cancellation error: {e}")
            return None
    
    @staticmethod
    def get_subscription(subscription_id: str) -> Optional[Dict[str, Any]]:
        """Get subscription by ID."""
        try:
            subscription = stripe.Subscription.retrieve(subscription_id)
            return subscription
        except stripe.error.StripeError as e:
            logger.error(f"Stripe subscription retrieval error: {e}")
            return None
    
    @staticmethod
    def list_prices() -> List[Dict[str, Any]]:
        """List all active prices."""
        try:
            prices = stripe.Price.list(active=True, expand=["data.product"])
            return prices.data
        except stripe.error.StripeError as e:
            logger.error(f"Stripe price listing error: {e}")
            return []
    
    @staticmethod
    def create_payment_intent(amount: int, currency: str = "usd", customer_id: str = None) -> Optional[Dict[str, Any]]:
        """
        Create a payment intent for one-time payments.
        Amount should be in cents.
        """
        try:
            payment_intent = stripe.PaymentIntent.create(
                amount=amount,
                currency=currency,
                customer=customer_id,
                automatic_payment_methods={"enabled": True}
            )
            return payment_intent
        except stripe.error.StripeError as e:
            logger.error(f"Stripe payment intent creation error: {e}")
            return None
    
    @staticmethod
    def construct_webhook_event(payload: bytes, sig_header: str) -> Optional[Dict[str, Any]]:
        """
        Construct and verify webhook event from Stripe.
        """
        try:
            event = stripe.Webhook.construct_event(
                payload, sig_header, settings.STRIPE_WEBHOOK_SECRET
            )
            return event
        except ValueError as e:
            logger.error(f"Invalid webhook payload: {e}")
            return None
        except stripe.error.SignatureVerificationError as e:
            logger.error(f"Invalid webhook signature: {e}")
            return None