from langchain.agents.agent import AgentExecutor
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from app.models.chat import ChatSession, ChatMessage

class LangChainAgentService:
    def __init__(self, agent_executor: AgentExecutor, db_session: AsyncSession):
        self.agent_executor = agent_executor
        self.db_session = db_session

    async def get_or_create_session(self, session_id: str) -> ChatSession:
        result = await self.db_session.execute(
            select(ChatSession).where(ChatSession.session_id == session_id)
        )
        session = result.scalars().first()
        if not session:
            session = ChatSession(session_id=session_id)
            self.db_session.add(session)
            await self.db_session.commit()
            await self.db_session.refresh(session)
        return session

    async def get_sql_answer(self, user_query: str, session_id: str) -> dict:
        session = await self.get_or_create_session(session_id)

        human_message = ChatMessage(
            session_id_fk=session.id, message_type="human", content=user_query
        )
        self.db_session.add(human_message)

        response = await self.agent_executor.ainvoke({"input": user_query})
        ai_response_content = response.get("output", "Sorry, I could not process your request.")

        ai_message = ChatMessage(
            session_id_fk=session.id, message_type="ai", content=ai_response_content
        )
        self.db_session.add(ai_message)

        await self.db_session.commit()

        return {"answer": ai_response_content, "session_id": session_id}