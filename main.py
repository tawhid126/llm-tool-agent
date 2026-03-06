"""
FastAPI Server for Autonomous Research Agent
"""

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Optional, Dict, Any
import uvicorn
from agent import AutonomousResearchAgent
from config import settings

# Initialize FastAPI app
app = FastAPI(
    title="Autonomous Research Agent API",
    description="AI-powered research agent that can search, scrape, and generate reports",
    version="1.0.0"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Global agent instance
agent: Optional[AutonomousResearchAgent] = None


# Request/Response Models
class ResearchRequest(BaseModel):
    query: str
    
    class Config:
        json_schema_extra = {
            "example": {
                "query": "Find top AI startups in healthcare and summarize them"
            }
        }


class ResearchResponse(BaseModel):
    success: bool
    query: str
    result: Optional[str] = None
    error: Optional[str] = None
    duration_seconds: Optional[float] = None
    timestamp: str


class HealthResponse(BaseModel):
    status: str
    message: str
    api_keys_configured: Dict[str, bool]


@app.on_event("startup")
async def startup_event():
    """Initialize the agent on startup"""
    global agent
    
    # Validate API keys
    if not settings.validate_keys():
        print("⚠️  Warning: OPENAI_API_KEY not configured. Please set it in .env file.")
        print("The server will start but requests will fail without API keys.")
    else:
        print("✅ API keys validated")
    
    # Initialize agent
    try:
        agent = AutonomousResearchAgent(
            openai_api_key=settings.openai_api_key,
            serper_api_key=settings.serper_api_key if settings.serper_api_key else None
        )
        print("✅ Research Agent initialized successfully")
    except Exception as e:
        print(f"❌ Failed to initialize agent: {e}")


@app.get("/", response_model=Dict[str, str])
async def root():
    """Root endpoint"""
    return {
        "message": "Welcome to Autonomous Research Agent API",
        "docs": "/docs",
        "health": "/health"
    }


@app.get("/health", response_model=HealthResponse)
async def health_check():
    """Health check endpoint"""
    return HealthResponse(
        status="healthy" if agent else "degraded",
        message="Agent is ready" if agent else "Agent not initialized",
        api_keys_configured={
            "openai": bool(settings.openai_api_key),
            "serper": bool(settings.serper_api_key)
        }
    )


@app.post("/research", response_model=ResearchResponse)
async def conduct_research(request: ResearchRequest):
    """
    Conduct research on a given query
    
    The agent will:
    1. Search the internet for relevant information
    2. Scrape and collect data from sources
    3. Analyze and summarize findings
    4. Generate a comprehensive report
    """
    if not agent:
        raise HTTPException(
            status_code=503,
            detail="Agent not initialized. Please check API key configuration."
        )
    
    if not request.query or len(request.query.strip()) == 0:
        raise HTTPException(
            status_code=400,
            detail="Query cannot be empty"
        )
    
    try:
        # Conduct research
        result = agent.research(request.query)
        
        return ResearchResponse(
            success=result["success"],
            query=result["query"],
            result=result.get("result"),
            error=result.get("error"),
            duration_seconds=result.get("duration_seconds"),
            timestamp=result["timestamp"]
        )
    
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Research failed: {str(e)}"
        )


@app.get("/examples")
async def get_examples():
    """Get example queries"""
    return {
        "examples": [
            {
                "query": "Find top AI startups in healthcare and summarize them",
                "description": "Research AI companies in healthcare sector"
            },
            {
                "query": "What are the latest trends in renewable energy?",
                "description": "Analyze current renewable energy trends"
            },
            {
                "query": "Research the impact of quantum computing on cybersecurity",
                "description": "Explore quantum computing's effect on security"
            },
            {
                "query": "Find and summarize recent breakthroughs in gene therapy",
                "description": "Medical research on gene therapy advances"
            },
            {
                "query": "Analyze the top 5 SaaS companies and their business models",
                "description": "Business analysis of SaaS industry leaders"
            }
        ]
    }


# Run the server
if __name__ == "__main__":
    print("🚀 Starting Autonomous Research Agent Server...")
    print(f"📍 Server will run on: http://{settings.host}:{settings.port}")
    print(f"📚 API Documentation: http://{settings.host}:{settings.port}/docs")
    
    uvicorn.run(
        "main:app",
        host=settings.host,
        port=settings.port,
        reload=True
    )
