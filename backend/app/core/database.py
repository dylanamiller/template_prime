import logging
from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, Session
from typing import Generator
from decimal import Decimal
from app.core.config import settings

logger = logging.getLogger(__name__)

# Build engine kwargs based on database type
engine_kwargs = {
    "echo": settings.DEBUG
}

# SQLite-specific configuration
if "sqlite" in settings.DATABASE_URL:
    engine_kwargs["connect_args"] = {"check_same_thread": False}
else:
    # PostgreSQL production settings with connection pooling
    engine_kwargs.update({
        "pool_size": 20,
        "max_overflow": 40,
        "pool_recycle": 3600,  # Recycle connections after 1 hour
        "pool_pre_ping": True  # Test connections before using
    })

engine = create_engine(settings.DATABASE_URL, **engine_kwargs)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base = declarative_base()


def get_db() -> Generator[Session, None, None]:
    """
    Database dependency for FastAPI endpoints.
    Yields a database session and ensures it's closed after use.
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def create_tables():
    """
    Create all database tables.
    Should be called during application startup.
    """
    Base.metadata.create_all(bind=engine)


def seed_default_plans():
    """
    Seed default subscription plans if none exist.
    Idempotent - safe to call multiple times.
    """
    from app.models.subscription import SubscriptionPlan

    db = SessionLocal()
    try:
        # Check if plans already exist
        if db.query(SubscriptionPlan).count() > 0:
            return

        plans = [
            SubscriptionPlan(
                name="Basic",
                description="Perfect for small teams getting started",
                stripe_price_id="price_basic_monthly",
                stripe_product_id="prod_basic",
                amount=Decimal("29.99"),
                currency="usd",
                interval="month",
                max_users=3,
                max_projects=50,
                features='["Up to 3 team members", "50 projects/month", "Basic features", "Email support"]',
                is_active=True
            ),
            SubscriptionPlan(
                name="Pro",
                description="For growing businesses with advanced needs",
                stripe_price_id="price_pro_monthly",
                stripe_product_id="prod_pro",
                amount=Decimal("79.99"),
                currency="usd",
                interval="month",
                max_users=10,
                max_projects=200,
                features='["Up to 10 team members", "200 projects/month", "Advanced features", "Priority support", "Analytics dashboard"]',
                is_active=True
            ),
            SubscriptionPlan(
                name="Enterprise",
                description="For large organizations with custom requirements",
                stripe_price_id="price_enterprise_monthly",
                stripe_product_id="prod_enterprise",
                amount=Decimal("199.99"),
                currency="usd",
                interval="month",
                max_users=None,
                max_projects=None,
                features='["Unlimited team members", "Unlimited projects", "All features", "24/7 support", "API access", "Dedicated account manager"]',
                is_active=True
            ),
        ]

        for plan in plans:
            db.add(plan)
        db.commit()
        logger.info("Default subscription plans created successfully")

    except Exception as e:
        logger.error(f"Error seeding plans: {e}")
        db.rollback()
    finally:
        db.close()