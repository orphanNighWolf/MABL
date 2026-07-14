from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import HTMLResponse

from backend.app.db import init_db
from backend.app.vector_db import init_vector_db
from backend.app.routes import runs, reports, vector

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup actions
    print("\n=== Starting FastAPI Server ===")
    
    # 1. Initialize databases
    try:
        await init_db()
        print("[Lifespan] Relational DB and checkpointers ready.")
    except Exception as e:
        print(f"[Lifespan] Error during database initialization: {e}")
        
    # 2. Initialize Qdrant
    init_vector_db()
    
    yield
    
    # Shutdown actions
    print("\n=== Stopping FastAPI Server ===")

app = FastAPI(
    title="Multi-Bagger Agentic Lab API",
    description="State machine agentic orchestrator backend using FastAPI, LangGraph, Qdrant, PostgreSQL, and Redis.",
    version="1.0.0",
    lifespan=lifespan
)

# Configure CORS Middleware (for Next.js Dashboard phase)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Restrict in production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Register routes
app.include_router(runs.router, prefix="/api")
app.include_router(reports.router, prefix="/api")
app.include_router(vector.router, prefix="/api")

@app.get("/", response_class=HTMLResponse)
async def read_root():
    return """
    <html>
        <head>
            <title>Multi-Bagger Agentic Lab API</title>
            <style>
                body {
                    font-family: 'Outfit', sans-serif;
                    background: linear-gradient(135deg, #0f172a, #1e1b4b);
                    color: #f1f5f9;
                    display: flex;
                    flex-direction: column;
                    align-items: center;
                    justify-content: center;
                    height: 100vh;
                    margin: 0;
                }
                .container {
                    background: rgba(255, 255, 255, 0.05);
                    backdrop-filter: blur(10px);
                    border: 1px solid rgba(255, 255, 255, 0.1);
                    padding: 3rem;
                    border-radius: 1.5rem;
                    box-shadow: 0 25px 50px -12px rgba(0, 0, 0, 0.5);
                    text-align: center;
                }
                h1 {
                    font-size: 2.5rem;
                    background: linear-gradient(to right, #38bdf8, #818cf8);
                    -webkit-background-clip: text;
                    -webkit-text-fill-color: transparent;
                    margin-bottom: 0.5rem;
                }
                p {
                    color: #94a3b8;
                    margin-bottom: 2rem;
                }
                a {
                    background: linear-gradient(to right, #0284c7, #4f46e5);
                    color: #fff;
                    text-decoration: none;
                    padding: 0.75rem 1.5rem;
                    border-radius: 0.5rem;
                    font-weight: bold;
                    transition: transform 0.2s, box-shadow 0.2s;
                }
                a:hover {
                    transform: translateY(-2px);
                    box-shadow: 0 10px 20px rgba(79, 70, 229, 0.4);
                }
            </style>
        </head>
        <body>
            <div class="container">
                <h1>Multi-Bagger Agentic Lab</h1>
                <p>FastAPI Backend Orchestrator is Running</p>
                <a href="/docs">Explore Swagger API Docs</a>
            </div>
        </body>
    </html>
    """
