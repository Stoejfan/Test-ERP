"""Seed script to populate the database with demo data."""
import asyncio
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

from app.config import get_settings
from app.core.auth.models import User, Role, Permission
from app.core.auth.service import hash_password

settings = get_settings()


async def seed():
    engine = create_async_engine(settings.DATABASE_URL)
    async_session = async_sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)

    async with async_session() as db:
        # Create default roles
        admin_role = Role(name="admin", description="Full access to all modules")
        viewer_role = Role(name="viewer", description="Read-only access")
        db.add(admin_role)
        db.add(viewer_role)
        await db.flush()

        # Create default permissions
        permissions = [
            "finance.invoice.read", "finance.invoice.create", "finance.invoice.update",
            "finance.account.read", "finance.account.create",
            "projects.project.read", "projects.project.create",
            "projects.task.read", "projects.task.create", "projects.task.update",
            "hr.employee.read", "hr.employee.create",
            "crm.contact.read", "crm.contact.create",
            "crm.deal.read", "crm.deal.create",
            "inventory.product.read", "inventory.product.create",
            "sales.quote.read", "sales.quote.create",
        ]
        for codename in permissions:
            perm = Permission(codename=codename)
            db.add(perm)
            admin_role.permissions.append(perm)

        # Create admin user
        admin_user = User(
            email="admin@erp.local",
            password_hash=hash_password("admin123"),
            full_name="Admin User",
            is_active=True,
        )
        admin_user.roles.append(admin_role)
        db.add(admin_user)

        # Create demo user
        demo_user = User(
            email="demo@erp.local",
            password_hash=hash_password("demo123"),
            full_name="Demo User",
            is_active=True,
        )
        demo_user.roles.append(viewer_role)
        db.add(demo_user)

        await db.commit()
        print("Seeded: admin@erp.local / admin123")
        print("Seeded: demo@erp.local / demo123")


if __name__ == "__main__":
    asyncio.run(seed())
