from sqlalchemy.ext.asyncio import session
from contextlib import asynccontextmanager
from fastapi import FastAPI, Depends, HTTPException, status
from fastapi.responses import StreamingResponse
from app.database import engine, Base, es_client, get_db, get_es, get_gemini
from app.models import ChatSessions, ChatRequest
from pydantic import BaseModel
from sqlalchemy.orm import Session
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from elasticsearch import AsyncElasticsearch
import uuid


@asynccontextmanager
async def lifespan(app: FastAPI):
    print("Starting server ...")
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    yield
    print("Shutting down")
    await es_client.close()
    await engine.dispose()

app = FastAPI(lifespan=lifespan)

@app.get("/")
def read_root():
    return {"message": "Welcome to CogniBooks API"}

@app.get("/search")
async def searching(query: str, es_client: AsyncElasticsearch = Depends(get_es), db = Depends(get_db), gemini = Depends(get_gemini)):
    response = await es_client.search(
        index = "book_chunks",
        body = {
            "query": {
                "match":{
                    "content": {
                        "query": query,
                        "fuzziness": "AUTO"
                    }
                }
            }
        },
        size = 10
    )
    hits = response["hits"]["hits"]

    if not hits:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="No results found")
    
    results = [hit["_source"]["content"] for hit in hits]
    chunks_ids = [hit["_id"] for hit in hits]

    context = "\n\n".join(results)

    first_prompt  = f"Dựa vào tài liệu dưới đây, hãy tóm tắt các kiến thức liên quan đến từ khoá {query}: \n{context}"
    gemini_response = await gemini.aio.models.generate_content(
        model='gemini-2.5-flash', 
        contents=first_prompt)
    summary = gemini_response.text

    chat_history = [
        {"role": "user", "content": f"Tìm kiếm từ khoá: {query}"},
        {"role": "model", "content": summary}
    ]

    session_id = str(uuid.uuid4())
    new_session = ChatSessions(
        session_id = session_id,
        keyword = query,
        chunk_ids = chunks_ids,
        chat_history = chat_history
    )
    db.add(new_session)
    await db.commit()
    await db.refresh(new_session)
    
    return {
        "session_id": session_id,
        "keyword": query,
        "results": results,
        "summary": summary
    }

class ChatRequest(BaseModel):
    session_id: str
    user_message: str

@app.post("/ask")
async def ask_llm(request: ChatRequest, query: str, db: AsyncSession = Depends(get_db), es = Depends(get_es), gemini = Depends(get_gemini)):
    session = await db.get(ChatSessions, request.session_id)

    if not session:
        raise HTTPException(status_code = status.HTTP_404_NOT_FOUND, detail = "Session not found")
    
    response  = await es.search(
        index = "book_chunks",
        body = {
            "query": {
                "ids": {
                    "values": session.chunk_ids
                }
            }
        }
    )
    
    chunks = [hit["_source"]["content"] for hit in response["hits"]["hits"]]
    context = "\n\n".join(chunks)
    
    next_prompt = f"Dựa vào lịch sử trò chuyện, hãy trả lời câu hỏi sau: {query}\n\n {context}"
    
    async def response_stream():
        response_stream = await gemini.aio.models.generate_content_stream(
            model = 'gemini-2.5-flash',
            contents = next_prompt
        )
        new_answer = ""

        async for chunk in response_stream:
            if chunk.text:
                new_answer += chunk.text
                yield f"data: {chunk.text}\n\n"

        updated_history = list(session.chat_history) #type:ignore
        updated_history.append({"role": "user", "content": request.user_message})
        updated_history.append({"role": "model", "content": new_answer})
    
        session.chat_history = updated_history
        await db.commit()

    return StreamingResponse(response_stream(), media_type="text/event-stream")