from contextlib import asynccontextmanager
from fastapi import FastAPI
from sqlalchemy import create_engine  # <-- import sync engine creator

from langchain_openai import ChatOpenAI
from langchain_community.agent_toolkits import create_sql_agent, SQLDatabaseToolkit
from langchain_community.utilities import SQLDatabase

from app.core.config import settings
from app.db.session import engine as async_engine  # your async engine
from app.api.v1.endpoints import chat as chat_router_v1


@asynccontextmanager
async def lifespan(app: FastAPI):
    # --- Startup ---

    # Create a sync engine for LangChain (psycopg2 driver)
    sync_url = str(settings.DATABASE_URL).replace("asyncpg", "psycopg2")
    sync_engine = create_engine(sync_url)

    # Initialize the LangChain SQLDatabase with sync engine
    db = SQLDatabase(engine=sync_engine)

    # Initialize the language model
    llm = ChatOpenAI(
        model="gpt-4",
        temperature=0,
        api_key=settings.OPENAI_API_KEY.get_secret_value(),
    )

    # Create the SQL agent toolkit
    toolkit = SQLDatabaseToolkit(db=db, llm=llm)

    # Create the agent executor
    agent_executor = create_sql_agent(
        llm=llm,
        toolkit=toolkit,
        verbose=True,
        agent_type="openai-tools",
    )

    # Store initialized resources in app state
    app.state.agent_executor = agent_executor
    app.state.sql_database = db

    print("--- Resources initialized ---")

    yield

    # --- Shutdown ---
    await async_engine.dispose()
    sync_engine.dispose()
    print("--- Resources cleaned up ---")


app = FastAPI(
    title=settings.PROJECT_NAME,
    lifespan=lifespan,
    openapi_url=f"{settings.API_V1_STR}/openapi.json",
)

# Include the API router
app.include_router(chat_router_v1.router, prefix=settings.API_V1_STR, tags=["chat"])
