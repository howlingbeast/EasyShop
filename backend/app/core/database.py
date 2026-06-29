from __future__ import annotations
# app/core/database.py
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession, async_sessionmaker
from sqlalchemy.orm import declarative_base
from sqlalchemy.orm.decl_api import DeclarativeMeta
from app.core.config import settings
from typing import AsyncGenerator, Any
import os

_connect_args = {}
if settings.DATABASE_URL.startswith("sqlite"):
    _connect_args["check_same_thread"] = False

engine = create_async_engine(
    settings.DATABASE_URL,
    echo=settings.DB_ECHO,
    connect_args=_connect_args,
    pool_pre_ping=True,
)

Base: DeclarativeMeta = declarative_base()

AsyncSessionLocal = async_sessionmaker(
    engine,
    class_=AsyncSession,
    expire_on_commit=False
)

async def get_db() -> AsyncGenerator[AsyncSession, Any]:
    async with AsyncSessionLocal() as session:
        yield session

async def init_db():
    """Initialize database - create tables and seed data if empty"""
    from app.models import user
    from app.models.product import Product
    from app.models.coupon import Coupon
    from decimal import Decimal
    from datetime import date, datetime
    from sqlalchemy import select, func
    from app.models.user import User
    from app.core.security import get_password_hash

    async with engine.begin() as conn:
        print("Tables to create:", list(Base.metadata.tables.keys()))
        await conn.run_sync(Base.metadata.create_all)
        print("Database tables created successfully")

    # Check if data already exists
    async with AsyncSessionLocal() as db:
        result = await db.execute(select(func.count()).select_from(Product))
        product_count = result.scalar() or 0

        if product_count == 0:
            print("Seeding initial data...")

            # 1. Create admin user
            result = await db.execute(select(func.count()).select_from(User))
            user_count = result.scalar() or 0
            if user_count == 0:
                admin = User(
                    username="admin", email="admin@example.com",
                    hashed_password=get_password_hash("Admin123456"),
                    full_name="管理员", is_active=True, is_superuser=True
                )
                db.add(admin)
                test = User(
                    username="testuser", email="test@example.com",
                    hashed_password=get_password_hash("Test123456"),
                    full_name="测试用户", is_active=True, is_superuser=False
                )
                db.add(test)

            # 2. Create products
            products_data = [
                {"name": "iPhone 15 Pro Max", "description": "苹果最新旗舰手机，A17 Pro芯片，钛金属设计", "price": 9999.00, "stock": 50, "category": "手机数码", "image_url": "data:image/svg+xml;base64,PHN2ZyB4bWxucz0iaHR0cDovL3d3dy53My5vcmcvMjAwMC9zdmciIHdpZHRoPSI0MDAiIGhlaWdodD0iMzAwIj48ZGVmcz48bGluZWFyR3JhZGllbnQgaWQ9ImJnIiB4MT0iMCUiIHkxPSIwJSIgeDI9IjEwMCUiIHkyPSIxMDAlIj48c3RvcCBvZmZzZXQ9IjAlIiBzdHlsZT0ic3RvcC1jb2xvcjojMWExYTJlIi8+PHN0b3Agb2Zmc2V0PSIxMDAlIiBzdHlsZT0ic3RvcC1jb2xvcjojMTYyMTNlIi8+PC9saW5lYXJHcmFkaWVudD48bGluZWFyR3JhZGllbnQgaWQ9InNjcmVlbiIgeDE9IjAlIiB5MT0iMCUiIHgyPSIxMDAlIiB5Mj0iMTAwJSI+PHN0b3Agb2Zmc2V0PSIwJSIgc3R5bGU9InN0b3AtY29sb3I6IzBmMzQ2MCIvPjxzdG9wIG9mZnNldD0iMTAwJSIgc3R5bGU9InN0b3AtY29sb3I6IzFhMWEyZSIvPjwvbGluZWFyR3JhZGllbnQ+PC9kZWZzPjxyZWN0IHdpZHRoPSI0MDAiIGhlaWdodD0iMzAwIiBmaWxsPSJ1cmwoI2JnKSIgcng9IjE2Ii8+PHJlY3QgeD0iMTU1IiB5PSI0MCIgd2lkdGg9IjkwIiBoZWlnaHQ9IjE4NSIgcng9IjE0IiBmaWxsPSIjMmQzNDM2Ii8+PHJlY3QgeD0iMTU5IiB5PSI0NCIgd2lkdGg9IjgyIiBoZWlnaHQ9IjE3NyIgcng9IjEyIiBmaWxsPSJ1cmwoI3NjcmVlbikiLz48cmVjdCB4PSIxODUiIHk9IjIxNSIgd2lkdGg9IjMwIiBoZWlnaHQ9IjYiIHJ4PSIzIiBmaWxsPSIjNjM2ZTcyIi8+PGNpcmNsZSBjeD0iMjAwIiBjeT0iNjUiIHI9IjYiIGZpbGw9IiMwZjM0NjAiIHN0cm9rZT0iIzNCODJGNiIgc3Ryb2tlLXdpZHRoPSIxIi8+PHJlY3QgeD0iMTc1IiB5PSI3MCIgd2lkdGg9IjUwIiBoZWlnaHQ9IjgwIiByeD0iNCIgZmlsbD0iIzBhMGExYSIgb3BhY2l0eT0iMC41Ii8+PGNpcmNsZSBjeD0iMjAwIiBjeT0iMTEwIiByPSI4IiBmaWxsPSIjM0I4MkY2IiBvcGFjaXR5PSIwLjMiLz48Y2lyY2xlIGN4PSIyMDAiIGN5PSIxMTAiIHI9IjQiIGZpbGw9IiMzQjgyRjYiIG9wYWNpdHk9IjAuNiIvPjx0ZXh0IHg9IjIwMCIgeT0iMjQ1IiBmb250LXNpemU9IjE0IiB0ZXh0LWFuY2hvcj0ibWlkZGxlIiBmaWxsPSIjRjhGQUZDIiBmb250LXdlaWdodD0iYm9sZCI+aVBob25lIDE1IFBybyBNYXg8L3RleHQ+PHRleHQgeD0iMjAwIiB5PSIyNjIiIGZvbnQtc2l6ZT0iMTEiIHRleHQtYW5jaG9yPSJtaWRkbGUiIGZpbGw9IiM5NEEzQjgiPnByaWNlPC90ZXh0Pjwvc3ZnPg=="},
                {"name": "MacBook Pro 14", "description": "M3 Pro芯片，14英寸Liquid Retina XDR显示屏", "price": 14999.00, "stock": 30, "category": "电脑办公", "image_url": "data:image/svg+xml;base64,PHN2ZyB4bWxucz0iaHR0cDovL3d3dy53My5vcmcvMjAwMC9zdmciIHdpZHRoPSI0MDAiIGhlaWdodD0iMzAwIj48ZGVmcz48bGluZWFyR3JhZGllbnQgaWQ9ImJnIiB4MT0iMCUiIHkxPSIwJSIgeDI9IjEwMCUiIHkyPSIxMDAlIj48c3RvcCBvZmZzZXQ9IjAlIiBzdHlsZT0ic3RvcC1jb2xvcjojMWExYTJlIi8+PHN0b3Agb2Zmc2V0PSIxMDAlIiBzdHlsZT0ic3RvcC1jb2xvcjojMTYyMTNlIi8+PC9saW5lYXJHcmFkaWVudD48L2RlZnM+PHJlY3Qgd2lkdGg9IjQwMCIgaGVpZ2h0PSIzMDAiIGZpbGw9InVybCgjYmcpIiByeD0iMTYiLz48cmVjdCB4PSIxMDAiIHk9IjU1IiB3aWR0aD0iMjAwIiBoZWlnaHQ9IjEyNSIgcng9IjgiIGZpbGw9IiMyZDM0MzYiLz48cmVjdCB4PSIxMDUiIHk9IjU4IiB3aWR0aD0iMTkwIiBoZWlnaHQ9IjExOCIgcng9IjQiIGZpbGw9IiMwYTBhMWEiLz48cmVjdCB4PSIxMDAiIHk9IjE4MCIgd2lkdGg9IjIwMCIgaGVpZ2h0PSIxMiIgcng9IjMiIGZpbGw9IiM2MzZlNzIiLz48cmVjdCB4PSIxODUiIHk9IjE5MiIgd2lkdGg9IjMwIiBoZWlnaHQ9IjQiIHJ4PSIyIiBmaWxsPSIjMWExYTJlIi8+PHJlY3QgeD0iMTIwIiB5PSI3MiIgd2lkdGg9IjE1NSIgaGVpZ2h0PSIzIiByeD0iMSIgZmlsbD0iIzNCODJGNiIgb3BhY2l0eT0iMC4wOCIvPjx0ZXh0IHg9IjIwMCIgeT0iMjI1IiBmb250LXNpemU9IjE0IiB0ZXh0LWFuY2hvcj0ibWlkZGxlIiBmaWxsPSIjRjhGQUZDIiBmb250LXdlaWdodD0iYm9sZCI+TWFjQm9vayBQcm8gMTQ8L3RleHQ+PHRleHQgeD0iMjAwIiB5PSIyNDIiIGZvbnQtc2l6ZT0iMTEiIHRleHQtYW5jaG9yPSJtaWRkbGUiIGZpbGw9IiM5NEEzQjgiPnByaWNlPC90ZXh0Pjwvc3ZnPg=="},
                {"name": "AirPods Pro 2", "description": "自适应降噪，MagSafe充电盒，USB-C接口", "price": 1899.00, "stock": 100, "category": "手机数码", "image_url": "data:image/svg+xml;base64,PHN2ZyB4bWxucz0iaHR0cDovL3d3dy53My5vcmcvMjAwMC9zdmciIHdpZHRoPSI0MDAiIGhlaWdodD0iMzAwIj48ZGVmcz48bGluZWFyR3JhZGllbnQgaWQ9ImJnIiB4MT0iMCUiIHkxPSIwJSIgeDI9IjEwMCUiIHkyPSIxMDAlIj48c3RvcCBvZmZzZXQ9IjAlIiBzdHlsZT0ic3RvcC1jb2xvcjojMWExYTJlIi8+PHN0b3Agb2Zmc2V0PSIxMDAlIiBzdHlsZT0ic3RvcC1jb2xvcjojMTYyMTNlIi8+PC9saW5lYXJHcmFkaWVudD48L2RlZnM+PHJlY3Qgd2lkdGg9IjQwMCIgaGVpZ2h0PSIzMDAiIGZpbGw9InVybCgjYmcpIiByeD0iMTYiLz48cmVjdCB4PSIxNjgiIHk9IjY1IiB3aWR0aD0iMjIiIGhlaWdodD0iMTMwIiByeD0iMTEiIGZpbGw9IiNmZmZmZmYiLz48cmVjdCB4PSIyMTAiIHk9IjY1IiB3aWR0aD0iMjIiIGhlaWdodD0iMTMwIiByeD0iMTEiIGZpbGw9IiNmZmZmZmYiLz48cmVjdCB4PSIxNjMiIHk9IjU1IiB3aWR0aD0iMzIiIGhlaWdodD0iMTYiIHJ4PSI0IiBmaWxsPSIjYjJiZWMzIi8+PHJlY3QgeD0iMjA1IiB5PSI1NSIgd2lkdGg9IjMyIiBoZWlnaHQ9IjE2IiByeD0iNCIgZmlsbD0iI2IyYmVjMyIvPjxyZWN0IHg9IjE3MyIgeT0iMTIwIiB3aWR0aD0iMTIiIGhlaWdodD0iNDAiIHJ4PSI2IiBmaWxsPSIjNjM2ZTcyIiBvcGFjaXR5PSIwLjMiLz48cmVjdCB4PSIyMTUiIHk9IjEyMCIgd2lkdGg9IjEyIiBoZWlnaHQ9IjQwIiByeD0iNiIgZmlsbD0iIzYzNmU3MiIgb3BhY2l0eT0iMC4zIi8+PHRleHQgeD0iMjAwIiB5PSIyMjUiIGZvbnQtc2l6ZT0iMTQiIHRleHQtYW5jaG9yPSJtaWRkbGUiIGZpbGw9IiNGOEZBRkMiIGZvbnQtd2VpZ2h0PSJib2xkIj5BaXJQb2RzIFBybyAyPC90ZXh0Pjx0ZXh0IHg9IjIwMCIgeT0iMjQyIiBmb250LXNpemU9IjExIiB0ZXh0LWFuY2hvcj0ibWlkZGxlIiBmaWxsPSIjOTRBM0I4Ij5wcmljZTwvdGV4dD48L3N2Zz4="},
                {"name": "小米手环8 Pro", "description": "1.74英寸AMOLED屏幕，独立GPS定位", "price": 399.00, "stock": 200, "category": "智能穿戴", "image_url": "data:image/svg+xml;base64,PHN2ZyB4bWxucz0iaHR0cDovL3d3dy53My5vcmcvMjAwMC9zdmciIHdpZHRoPSI0MDAiIGhlaWdodD0iMzAwIj48ZGVmcz48bGluZWFyR3JhZGllbnQgaWQ9ImJnIiB4MT0iMCUiIHkxPSIwJSIgeDI9IjEwMCUiIHkyPSIxMDAlIj48c3RvcCBvZmZzZXQ9IjAlIiBzdHlsZT0ic3RvcC1jb2xvcjojMWExYTJlIi8+PHN0b3Agb2Zmc2V0PSIxMDAlIiBzdHlsZT0ic3RvcC1jb2xvcjojMTYyMTNlIi8+PC9saW5lYXJHcmFkaWVudD48L2RlZnM+PHJlY3Qgd2lkdGg9IjQwMCIgaGVpZ2h0PSIzMDAiIGZpbGw9InVybCgjYmcpIiByeD0iMTYiLz48cmVjdCB4PSIxNzMiIHk9IjQ1IiB3aWR0aD0iNTQiIGhlaWdodD0iMTQwIiByeD0iMTgiIGZpbGw9IiMyZDM0MzYiIHN0cm9rZT0iIzNCODJGNiIgc3Ryb2tlLXdpZHRoPSIxLjUiLz48cmVjdCB4PSIxNzgiIHk9IjUyIiB3aWR0aD0iNDQiIGhlaWdodD0iMTI2IiByeD0iMTQiIGZpbGw9IiMwYTBhMWEiLz48Y2lyY2xlIGN4PSIyMDAiIGN5PSI5MCIgcj0iMTQiIGZpbGw9IiMzQjgyRjYiIG9wYWNpdHk9IjAuMTUiLz48Y2lyY2xlIGN4PSIyMDAiIGN5PSI5MCIgcj0iMTAiIGZpbGw9IiMzQjgyRjYiIG9wYWNpdHk9IjAuMjUiLz48bGluZSB4MT0iMjAwIiB5MT0iOTAiIHgyPSIyMDAiIHkyPSI3OCIgc3Ryb2tlPSIjM0I4MkY2IiBzdHJva2Utd2lkdGg9IjIiIHN0cm9rZS1saW5lY2FwPSJyb3VuZCIvPjxsaW5lIHgxPSIyMDAiIHkxPSI5MCIgeDI9IjIxMCIgeTI9IjkwIiBzdHJva2U9IiMzQjgyRjYiIHN0cm9rZS13aWR0aD0iMiIgc3Ryb2tlLWxpbmVjYXA9InJvdW5kIi8+PHJlY3QgeD0iMTcwIiB5PSIxMzciIHdpZHRoPSI2MCIgaGVpZ2h0PSIyMCIgcng9IjEwIiBmaWxsPSIjNjM2ZTcyIi8+PHJlY3QgeD0iMTQ4IiB5PSIxNDAiIHdpZHRoPSIxMDQiIGhlaWdodD0iMTQiIHJ4PSI3IiBmaWxsPSIjMmQzNDM2Ii8+PHRleHQgeD0iMjAwIiB5PSIyMjIiIGZvbnQtc2l6ZT0iMTQiIHRleHQtYW5jaG9yPSJtaWRkbGUiIGZpbGw9IiNGOEZBRkMiIGZvbnQtd2VpZ2h0PSJib2xkIj5icmFjZWxldDwvdGV4dD48dGV4dCB4PSIyMDAiIHk9IjI0MiIgZm9udC1zaXplPSIxMSIgdGV4dC1hbmNob3I9Im1pZGRsZSIgZmlsbD0iIzk0QTNCOCI+cHJpY2U8L3RleHQ+PC9zdmc+"},
                {"name": "Sony WH-1000XM5", "description": "旗舰级降噪头戴耳机，30小时续航", "price": 2499.00, "stock": 80, "category": "手机数码", "image_url": "data:image/svg+xml;base64,PHN2ZyB4bWxucz0iaHR0cDovL3d3dy53My5vcmcvMjAwMC9zdmciIHdpZHRoPSI0MDAiIGhlaWdodD0iMzAwIj48ZGVmcz48bGluZWFyR3JhZGllbnQgaWQ9ImJnIiB4MT0iMCUiIHkxPSIwJSIgeDI9IjEwMCUiIHkyPSIxMDAlIj48c3RvcCBvZmZzZXQ9IjAlIiBzdHlsZT0ic3RvcC1jb2xvcjojMWExYTJlIi8+PHN0b3Agb2Zmc2V0PSIxMDAlIiBzdHlsZT0ic3RvcC1jb2xvcjojMTYyMTNlIi8+PC9saW5lYXJHcmFkaWVudD48L2RlZnM+PHJlY3Qgd2lkdGg9IjQwMCIgaGVpZ2h0PSIzMDAiIGZpbGw9InVybCgjYmcpIiByeD0iMTYiLz48cGF0aCBkPSJNIDE0NSAxMzAgUSAxNDUgNjggMjAwIDY4IFEgMjU1IDY4IDI1NSAxMzAiIGZpbGw9Im5vbmUiIHN0cm9rZT0iI2IyYmVjMyIgc3Ryb2tlLXdpZHRoPSI1IiBzdHJva2UtbGluZWNhcD0icm91bmQiLz48ZWxsaXBzZSBjeD0iMTQ1IiBjeT0iMTY1IiByeD0iMjYiIHJ5PSIzMCIgZmlsbD0iIzJkMzQzNiIgc3Ryb2tlPSIjZGZlNmU5IiBzdHJva2Utd2lkdGg9IjMiLz48ZWxsaXBzZSBjeD0iMjU1IiBjeT0iMTY1IiByeD0iMjYiIHJ5PSIzMCIgZmlsbD0iIzJkMzQzNiIgc3Ryb2tlPSIjZGZlNmU5IiBzdHJva2Utd2lkdGg9IjMiLz48ZWxsaXBzZSBjeD0iMTQ1IiBjeT0iMTY1IiByeD0iMTgiIHJ5PSIyMiIgZmlsbD0iIzYzNmU3MiIgb3BhY2l0eT0iMC40Ii8+PGVsbGlwc2UgY3g9IjI1NSIgY3k9IjE2NSIgcng9IjE4IiByeT0iMjIiIGZpbGw9IiM2MzZlNzIiIG9wYWNpdHk9IjAuNCIvPjx0ZXh0IHg9IjIwMCIgeT0iMjI1IiBmb250LXNpemU9IjE0IiB0ZXh0LWFuY2hvcj0ibWlkZGxlIiBmaWxsPSIjRjhGQUZDIiBmb250LXdlaWdodD0iYm9sZCI+U29ueSBXSC0xMDAwWE01PC90ZXh0Pjx0ZXh0IHg9IjIwMCIgeT0iMjQyIiBmb250LXNpemU9IjExIiB0ZXh0LWFuY2hvcj0ibWlkZGxlIiBmaWxsPSIjOTRBM0I4Ij5wcmljZTwvdGV4dD48L3N2Zz4="},
                {"name": "任天堂Switch OLED", "description": "7英寸OLED屏幕，续航约4.5-9小时", "price": 2599.00, "stock": 60, "category": "游戏娱乐", "image_url": "data:image/svg+xml;base64,PHN2ZyB4bWxucz0iaHR0cDovL3d3dy53My5vcmcvMjAwMC9zdmciIHdpZHRoPSI0MDAiIGhlaWdodD0iMzAwIj48ZGVmcz48bGluZWFyR3JhZGllbnQgaWQ9ImJnIiB4MT0iMCUiIHkxPSIwJSIgeDI9IjEwMCUiIHkyPSIxMDAlIj48c3RvcCBvZmZzZXQ9IjAlIiBzdHlsZT0ic3RvcC1jb2xvcjojMWExYTJlIi8+PHN0b3Agb2Zmc2V0PSIxMDAlIiBzdHlsZT0ic3RvcC1jb2xvcjojMTYyMTNlIi8+PC9saW5lYXJHcmFkaWVudD48L2RlZnM+PHJlY3Qgd2lkdGg9IjQwMCIgaGVpZ2h0PSIzMDAiIGZpbGw9InVybCgjYmcpIiByeD0iMTYiLz48cmVjdCB4PSI5NSIgeT0iNjUiIHdpZHRoPSI3MCIgaGVpZ2h0PSIxMzAiIHJ4PSIxMCIgZmlsbD0iI0VGNDQ0NCIgb3BhY2l0eT0iMC4yIi8+PHJlY3QgeD0iMjM1IiB5PSI2NSIgd2lkdGg9IjcwIiBoZWlnaHQ9IjEzMCIgcng9IjEwIiBmaWxsPSIjM0I4MkY2IiBvcGFjaXR5PSIwLjIiLz48cmVjdCB4PSIxNjIiIHk9Ijc1IiB3aWR0aD0iNzYiIGhlaWdodD0iMTEwIiByeD0iNiIgZmlsbD0iIzFhMWEyZSIvPjxyZWN0IHg9IjE2NSIgeT0iNzgiIHdpZHRoPSI3MCIgaGVpZ2h0PSIxMDQiIHJ4PSI0IiBmaWxsPSIjMGEwYTFhIi8+PGNpcmNsZSBjeD0iMTMwIiBjeT0iOTUiIHI9IjciIGZpbGw9IiNFRjQ0NDQiIG9wYWNpdHk9IjAuOCIvPjxjaXJjbGUgY3g9IjI3MCIgY3k9Ijk1IiByPSI3IiBmaWxsPSIjM0I4MkY2IiBvcGFjaXR5PSIwLjgiLz48cmVjdCB4PSIxODUiIHk9IjE2OCIgd2lkdGg9IjMwIiBoZWlnaHQ9IjUiIHJ4PSIyIiBmaWxsPSIjNjM2ZTcyIi8+PHRleHQgeD0iMjAwIiB5PSIyMjUiIGZvbnQtc2l6ZT0iMTQiIHRleHQtYW5jaG9yPSJtaWRkbGUiIGZpbGw9IiNGOEZBRkMiIGZvbnQtd2VpZ2h0PSJib2xkIj5Td2l0Y2ggT0xFRDwvdGV4dD48dGV4dCB4PSIyMDAiIHk9IjI0MiIgZm9udC1zaXplPSIxMSIgdGV4dC1hbmNob3I9Im1pZGRsZSIgZmlsbD0iIzk0QTNCOCI+cHJpY2U8L3RleHQ+PC9zdmc+"},
                {"name": "戴尔XPS 15", "description": "15.6英寸OLED屏，i7-13700H，RTX4070", "price": 18999.00, "stock": 25, "category": "电脑办公", "image_url": "data:image/svg+xml;base64,PHN2ZyB4bWxucz0iaHR0cDovL3d3dy53My5vcmcvMjAwMC9zdmciIHdpZHRoPSI0MDAiIGhlaWdodD0iMzAwIj48ZGVmcz48bGluZWFyR3JhZGllbnQgaWQ9ImJnIiB4MT0iMCUiIHkxPSIwJSIgeDI9IjEwMCUiIHkyPSIxMDAlIj48c3RvcCBvZmZzZXQ9IjAlIiBzdHlsZT0ic3RvcC1jb2xvcjojMWExYTJlIi8+PHN0b3Agb2Zmc2V0PSIxMDAlIiBzdHlsZT0ic3RvcC1jb2xvcjojMTYyMTNlIi8+PC9saW5lYXJHcmFkaWVudD48L2RlZnM+PHJlY3Qgd2lkdGg9IjQwMCIgaGVpZ2h0PSIzMDAiIGZpbGw9InVybCgjYmcpIiByeD0iMTYiLz48cmVjdCB4PSIxMDAiIHk9IjU1IiB3aWR0aD0iMjAwIiBoZWlnaHQ9IjEyNSIgcng9IjYiIGZpbGw9IiNiMmJlYzMiLz48cmVjdCB4PSIxMDMiIHk9IjU4IiB3aWR0aD0iMTk0IiBoZWlnaHQ9IjExOCIgcng9IjQiIGZpbGw9IiMwYTBhMWEiLz48cmVjdCB4PSIxMDAiIHk9IjE4MCIgd2lkdGg9IjIwMCIgaGVpZ2h0PSIxMiIgcng9IjMiIGZpbGw9IiNiMmJlYzMiLz48cmVjdCB4PSIxODUiIHk9IjE5MiIgd2lkdGg9IjMwIiBoZWlnaHQ9IjQiIHJ4PSIyIiBmaWxsPSIjNjM2ZTcyIi8+PHRleHQgeD0iMjAwIiB5PSIyMjUiIGZvbnQtc2l6ZT0iMTQiIHRleHQtYW5jaG9yPSJtaWRkbGUiIGZpbGw9IiNGOEZBRkMiIGZvbnQtd2VpZ2h0PSJib2xkIj5EZWxsIFhQUyAxNTwvdGV4dD48dGV4dCB4PSIyMDAiIHk9IjI0MiIgZm9udC1zaXplPSIxMSIgdGV4dC1hbmNob3I9Im1pZGRsZSIgZmlsbD0iIzk0QTNCOCI+cHJpY2U8L3RleHQ+PC9zdmc+"},
            ]
            for p in products_data:
                db.add(Product(**p))

            # 3. Create coupons
            today = date.today()
            coupons_data = [
                {"code": "NEW50", "name": "新用户满减券", "description": "新用户专享，满100减50", "type": "fixed", "value": 50.0, "min_amount": 100.0, "start_date": today, "end_date": date(today.year + 1 if today.month == 12 else today.year, (today.month % 12) + 1, today.day)},
                {"code": "SALE20", "name": "全场折扣券", "description": "全场商品8折优惠", "type": "percent", "value": 20.0, "min_amount": 0.0, "start_date": today, "end_date": date(today.year + 1 if today.month == 12 else today.year, (today.month % 12) + 1, today.day)},
                {"code": "VIP100", "name": "VIP满减券", "description": "VIP专享，满500减100", "type": "fixed", "value": 100.0, "min_amount": 500.0, "start_date": today, "end_date": date(today.year + 1 if today.month == 12 else today.year, (today.month % 12) + 1, today.day)},
            ]
            for c in coupons_data:
                db.add(Coupon(**c))

            await db.commit()
            print("Seed data created: admin/testuser accounts, 7 products, 3 coupons")

            # 4. Create sample reviews
            from app.models.review import Review
            result = await db.execute(select(func.count()).select_from(Review))
            review_count = result.scalar() or 0
            if review_count == 0:
                review_data = [
                    {"user_id": 1, "product_id": 1, "rating": 5, "content": "非常满意！A17 Pro芯片性能强劲，钛金属设计手感一流，拍照效果惊艳。"},
                    {"user_id": 1, "product_id": 2, "rating": 4, "content": "M3 Pro芯片性能足够日常使用，屏幕素质顶级，续航也很不错。就是价格偏高。"},
                    {"user_id": 1, "product_id": 3, "rating": 5, "content": "降噪效果非常好，音质出色，佩戴舒适。充电盒支持MagSafe很方便。"},
                    {"user_id": 1, "product_id": 5, "rating": 4, "content": "降噪效果顶级，佩戴舒适度不错，音质中规中矩。续航很满意。"},
                    {"user_id": 2, "product_id": 1, "rating": 4, "content": "第一次用iPhone，系统很流畅，拍照效果确实好。就是充电速度不如安卓。"},
                    {"user_id": 2, "product_id": 3, "rating": 5, "content": "AirPods Pro 2的降噪让我惊喜，在地铁上完全听不到噪音。强烈推荐！"},
                    {"user_id": 2, "product_id": 6, "rating": 5, "content": "OLED屏幕效果太好了，掌机模式玩塞尔达体验满分。续航比预期好。"},
                ]
                for r in review_data:
                    db.add(Review(**r))
                await db.commit()
                print("Sample reviews created: 7 reviews")

async def close_db():
    """Close database connections"""
    await engine.dispose()
    print("Database connections closed")
