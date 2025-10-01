from typing import AsyncGenerator
from fastapi import APIRouter, Depends, Request
from sqlalchemy.ext.asyncio import AsyncSession

from app.schemas.chat import ChatRequest, ChatResponse
from app.services.langchain_agent import LangChainAgentService
from app.db.session import AsyncSessionLocal

router = APIRouter()

async def get_db_session() -> AsyncGenerator:
    async with AsyncSessionLocal() as session:
        yield session

def get_agent_service(
    request: Request,
    db_session: AsyncSession = Depends(get_db_session)
) -> LangChainAgentService:
    agent_executor = request.app.state.agent_executor
    return LangChainAgentService(agent_executor=agent_executor, db_session=db_session)

@router.post("/chat", response_model=ChatResponse)
async def handle_chat(
    chat_request: ChatRequest,
    agent_service: LangChainAgentService = Depends(get_agent_service),
):
    result = await agent_service.get_sql_answer(
        user_query=chat_request.query, session_id=chat_request.session_id
    )
    return ChatResponse(answer=result["answer"], session_id=result["session_id"])