import uuid
from datetime import datetime
from typing import Optional, List, Dict, Any
from sqlmodel import SQLModel, Field, Relationship, JSON
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy.orm import sessionmaker
from backend.app.config import settings

# Database URLs
ASYNC_DB_URL = settings.DATABASE_URL
PSYG_DB_URL = settings.DATABASE_URL.replace("postgresql+asyncpg://", "postgresql://")

# SQLModel DB setup
engine = create_async_engine(ASYNC_DB_URL, echo=False, future=True)
async_session_maker = sessionmaker(
    engine, class_=AsyncSession, expire_on_commit=False
)

class ProjectRun(SQLModel, table=True):
    __tablename__ = "project_runs"

    id: uuid.UUID = Field(default_factory=uuid.uuid4, primary_key=True)
    project_name: str = Field(index=True)
    status: str = Field(default="PLANNING")  # PLANNING, DEVELOPING, TESTING, WAITING_FOR_CLIENT, DEPLOYED, FAILED
    thread_id: str = Field(index=True)
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)

    artifacts: List["ProjectArtifact"] = Relationship(back_populates="run", cascade_delete=True)
    logs: List["CWDLog"] = Relationship(back_populates="run", cascade_delete=True)
    messages: List["ProjectMessage"] = Relationship(back_populates="run", cascade_delete=True)
    memories: List["ProjectMemory"] = Relationship(back_populates="run", cascade_delete=True)

class ProjectArtifact(SQLModel, table=True):
    __tablename__ = "project_artifacts"

    id: uuid.UUID = Field(default_factory=uuid.uuid4, primary_key=True)
    run_id: uuid.UUID = Field(foreign_key="project_runs.id")
    
    # Store JSON structures using SQLAlchemy's JSON type
    specs: Dict[str, Any] = Field(default_factory=dict, sa_type=JSON)
    codebase: Dict[str, Any] = Field(default_factory=dict, sa_type=JSON)
    test_results: Dict[str, Any] = Field(default_factory=dict, sa_type=JSON)
    
    deployment_url: str = Field(default="")
    created_at: datetime = Field(default_factory=datetime.utcnow)

    run: ProjectRun = Relationship(back_populates="artifacts")

class CWDLog(SQLModel, table=True):
    __tablename__ = "cwd_logs"

    id: uuid.UUID = Field(default_factory=uuid.uuid4, primary_key=True)
    run_id: uuid.UUID = Field(foreign_key="project_runs.id")
    agent: str
    action: str  # REPORT, BLOCKER, APPROVE, VETO
    content: str
    created_at: datetime = Field(default_factory=datetime.utcnow)

    run: ProjectRun = Relationship(back_populates="logs")

class ProjectMessage(SQLModel, table=True):
    __tablename__ = "project_messages"

    id: uuid.UUID = Field(default_factory=uuid.uuid4, primary_key=True)
    run_id: uuid.UUID = Field(foreign_key="project_runs.id")
    from_agent: str
    to_agent: str
    msg_type: str
    subject: str
    context: str
    payload: str
    risk: str
    action_needed: str
    priority: str = Field(default="")
    created_at: datetime = Field(default_factory=datetime.utcnow)

    run: ProjectRun = Relationship(back_populates="messages")

class ProjectMemory(SQLModel, table=True):
    __tablename__ = "project_memories"

    id: uuid.UUID = Field(default_factory=uuid.uuid4, primary_key=True)
    run_id: Optional[uuid.UUID] = Field(default=None, foreign_key="project_runs.id", nullable=True)
    memory_type: str  # ARCHITECTURE, BUG, SCHEMA, BOTTLENECK, CLIENT_PREFERENCE, RETRO
    agent: str = Field(default="ALL")  # Security, Frontend, Database, Backend, CWD, etc.
    content: str
    metadata_json: Dict[str, Any] = Field(default_factory=dict, sa_type=JSON)
    created_at: datetime = Field(default_factory=datetime.utcnow)

    run: Optional[ProjectRun] = Relationship(back_populates="memories")

async def init_db():
    # Setup standard relational tables
    async with engine.begin() as conn:
        await conn.run_sync(SQLModel.metadata.create_all)

    # Setup LangGraph checkpointer tables
    from langgraph.checkpoint.postgres.aio import AsyncPostgresSaver
    async with AsyncPostgresSaver.from_conn_string(PSYG_DB_URL) as saver:
        await saver.setup()

async def get_async_db():
    async with async_session_maker() as session:
        yield session
