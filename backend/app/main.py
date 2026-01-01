"""
Main FastAPI application.
"""
import logging
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.config import settings
from app.database import engine, Base
from app.api import incidents, ingest, demo, patterns, settings as settings_api

# Configure logging
logging.basicConfig(
    level=getattr(logging, settings.log_level),
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan events."""
    # Startup
    logger.info("Starting RCA Copilot backend...")

    # Create tables
    Base.metadata.create_all(bind=engine)
    logger.info("Database tables created/verified")

    # Auto-generate demo incidents if configured
    if settings.auto_generate_demo:
        try:
            from app.database import SessionLocal
            from app.services.demo_generator import DemoGenerator
            from app.services.analysis.timeline_builder import TimelineBuilder
            from app.services.analysis.hypothesis_generator import HypothesisGenerator
            from app.services.analysis.pattern_matcher import PatternMatcher
            from app.services.postmortem_generator import PostmortemGenerator
            from app.models.incident import Incident

            db = SessionLocal()

            # Check if we already have incidents
            existing_count = db.query(Incident).count()

            if existing_count == 0:
                logger.info("Generating demo incidents...")
                generator = DemoGenerator(db)
                incidents_created = generator.generate_demo_incidents(count=3)

                # Run analysis
                for incident in incidents_created:
                    timeline_builder = TimelineBuilder(db)
                    timeline_builder.build_timeline(incident)

                    hypothesis_generator = HypothesisGenerator(db)
                    hypothesis_generator.generate_hypotheses(incident)

                    pattern_matcher = PatternMatcher(db)
                    pattern_matcher.match_patterns(incident)

                    postmortem_generator = PostmortemGenerator(db)
                    await postmortem_generator.generate_postmortem(incident)

                logger.info(f"Generated {len(incidents_created)} demo incidents")

            db.close()
        except Exception as e:
            logger.error(f"Failed to generate demo incidents: {e}")

    logger.info(f"RCA Copilot started successfully on {settings.backend_host}:{settings.backend_port}")

    yield

    # Shutdown
    logger.info("Shutting down RCA Copilot...")


# Create FastAPI app
app = FastAPI(
    title="RCA Copilot API",
    description="AI-Powered Incident Root Cause Assistant",
    version="1.0.0",
    lifespan=lifespan
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(incidents.router)
app.include_router(ingest.router)
app.include_router(demo.router)
app.include_router(patterns.router)
app.include_router(settings_api.router)


@app.get("/")
def root():
    """Root endpoint."""
    return {
        "name": "RCA Copilot API",
        "version": "1.0.0",
        "description": "AI-Powered Incident Root Cause Assistant",
        "docs": "/docs"
    }


@app.get("/api/health")
def health_check():
    """Health check endpoint."""
    return {
        "status": "healthy",
        "ai_provider": settings.ai_provider,
        "database": "connected"
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "app.main:app",
        host=settings.backend_host,
        port=settings.backend_port,
        reload=True
    )
