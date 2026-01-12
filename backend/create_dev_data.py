#!/usr/bin/env python3
"""
Development data creation script.
Creates test users, subscription plans, and sample data for development.
"""

import sys
import os
from decimal import Decimal

# Add the app directory to Python path
sys.path.append(os.path.join(os.path.dirname(__file__), 'app'))

from app.core.database import SessionLocal, create_tables
from app.core.security import get_password_hash
from app.models.user import User
from app.models.subscription import SubscriptionPlan


def create_dev_user():
    """Create a development user account."""
    db = SessionLocal()
    try:
        # Check if dev user already exists
        existing_user = db.query(User).filter(User.email == "dev@example.com").first()
        if existing_user:
            print("Development user already exists")
            return existing_user
        
        # Create development user
        dev_user = User(
            name="Dev User",
            email="dev@example.com",
            business_name="Dev Company",
            subscription_tier="free",
            hashed_password=get_password_hash("devpassword123"),
            is_active=True,
            is_verified=True
        )
        
        db.add(dev_user)
        db.commit()
        db.refresh(dev_user)
        
        print(f"Created development user: {dev_user.email}")
        print("Login credentials:")
        print("  Email: dev@example.com")
        print("  Password: devpassword123")
        
        return dev_user
        
    except Exception as e:
        print(f"Error creating development user: {e}")
        db.rollback()
        return None
    finally:
        db.close()


def create_subscription_plans():
    """Create sample subscription plans."""
    db = SessionLocal()
    try:
        # Check if plans already exist
        existing_plans = db.query(SubscriptionPlan).count()
        if existing_plans > 0:
            print("Subscription plans already exist")
            return
        
        plans = [
            {
                "name": "Basic",
                "description": "Perfect for small teams getting started",
                "stripe_price_id": "price_basic_monthly",  # Replace with actual Stripe price IDs
                "stripe_product_id": "prod_basic",
                "amount": Decimal("9.99"),
                "currency": "usd",
                "interval": "month",
                "max_users": 5,
                "max_projects": 10,
                "features": '["Basic support", "5 team members", "10 projects"]'
            },
            {
                "name": "Pro",
                "description": "For growing businesses with advanced needs",
                "stripe_price_id": "price_pro_monthly",  # Replace with actual Stripe price IDs
                "stripe_product_id": "prod_pro",
                "amount": Decimal("29.99"),
                "currency": "usd",
                "interval": "month",
                "max_users": 25,
                "max_projects": 100,
                "features": '["Priority support", "25 team members", "100 projects", "Advanced analytics"]'
            },
            {
                "name": "Enterprise",
                "description": "For large organizations with custom requirements",
                "stripe_price_id": "price_enterprise_monthly",  # Replace with actual Stripe price IDs
                "stripe_product_id": "prod_enterprise",
                "amount": Decimal("99.99"),
                "currency": "usd",
                "interval": "month",
                "max_users": None,  # Unlimited
                "max_projects": None,  # Unlimited
                "features": '["24/7 support", "Unlimited users", "Unlimited projects", "Custom integrations", "Dedicated account manager"]'
            }
        ]
        
        for plan_data in plans:
            plan = SubscriptionPlan(**plan_data)
            db.add(plan)
        
        db.commit()
        print("Created subscription plans:")
        for plan_data in plans:
            print(f"  - {plan_data['name']}: ${plan_data['amount']}/{plan_data['interval']}")
        
    except Exception as e:
        print(f"Error creating subscription plans: {e}")
        db.rollback()
    finally:
        db.close()


def main():
    """Main function to create all development data."""
    print("Creating development data...")
    
    # Create database tables
    create_tables()
    print("Database tables created/verified")
    
    # Create development user
    create_dev_user()
    
    # Create subscription plans
    create_subscription_plans()
    
    print("\nDevelopment data creation complete!")
    print("\nNext steps:")
    print("1. Set up your Stripe account and get API keys")
    print("2. Create products and prices in Stripe dashboard")
    print("3. Update the stripe_price_id and stripe_product_id values in the database")
    print("4. Add your Stripe keys to the .env file")
    print("5. Start the development server: uvicorn app.main:app --reload")


if __name__ == "__main__":
    main()