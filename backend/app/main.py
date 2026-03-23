from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import get_settings
from app.core.events.bus import event_bus
from app.core.exceptions import register_exception_handlers
from app.core.middleware import register_middleware


def create_app() -> FastAPI:
    settings = get_settings()

    application = FastAPI(
        title=settings.APP_NAME,
        debug=settings.DEBUG,
        description="AI-First ERP System",
        version="0.1.0",
    )

    # CORS
    origins = [o.strip() for o in settings.CORS_ORIGINS.split(",")]
    application.add_middleware(
        CORSMiddleware,
        allow_origins=origins,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    # Exception handlers
    register_exception_handlers(application)

    # Middleware
    register_middleware(application)

    # Health check
    @application.get("/health")
    async def health_check():
        return {"status": "healthy"}

    # Routers
    from app.modules.auth.router import router as auth_router
    from app.modules.finance.router import router as finance_router
    from app.modules.projects.router import router as projects_router
    from app.modules.hr.router import router as hr_router
    from app.modules.crm.router import router as crm_router
    from app.modules.inventory.router import router as inventory_router
    from app.modules.sales.router import router as sales_router
    from app.core.ai.router import router as ai_router

    application.include_router(auth_router, prefix="/api/v1/auth", tags=["auth"])
    application.include_router(finance_router, prefix="/api/v1/finance", tags=["finance"])
    application.include_router(projects_router, prefix="/api/v1/projects", tags=["projects"])
    application.include_router(hr_router, prefix="/api/v1/hr", tags=["hr"])
    application.include_router(crm_router, prefix="/api/v1/crm", tags=["crm"])
    application.include_router(inventory_router, prefix="/api/v1/inventory", tags=["inventory"])
    application.include_router(sales_router, prefix="/api/v1/sales", tags=["sales"])
    application.include_router(ai_router, prefix="/api/v1/ai", tags=["ai"])

    # Startup event
    @application.on_event("startup")
    async def on_startup():
        # Initialize the event bus (import handlers so they register)
        _ = event_bus
        # Import AI tools to register them
        try:
            import app.modules.finance.ai_tools  # noqa: F401
            import app.modules.projects.ai_tools  # noqa: F401
        except ImportError:
            pass

    return application


app = create_app()
