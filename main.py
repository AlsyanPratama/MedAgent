import uuid
from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field
from google.adk.runners import Runner
from google.adk.sessions import InMemorySessionService
from google.genai import types

from clinic_agent.agent import root_agent, mask_pii

APP_NAME = "clinic"
session_service = InMemorySessionService()
runner = Runner(agent=root_agent, app_name=APP_NAME, session_service=session_service)

app = FastAPI(title="MedAgent")
app.mount("/static", StaticFiles(directory="static"), name="static")


class ChatIn(BaseModel):
    session_id: str | None = None
    message: str = Field(min_length=1, max_length=500)


@app.get("/")
def index():
    return FileResponse("static/index.html")


@app.get("/healthz")
def healthz():
    return {"ok": True}


@app.post("/chat")
async def chat(body: ChatIn):
    sid = body.session_id or str(uuid.uuid4())
    user_id = "web-user"
    session = await session_service.get_session(
        app_name=APP_NAME, user_id=user_id, session_id=sid
    )
    if session is None:
        await session_service.create_session(
            app_name=APP_NAME, user_id=user_id, session_id=sid
        )

    safe_text = mask_pii(body.message.strip())
    content = types.Content(role="user", parts=[types.Part(text=safe_text)])

    reply = ""
    try:
        async for event in runner.run_async(
            user_id=user_id, session_id=sid, new_message=content
        ):
            if event.is_final_response() and event.content and event.content.parts:
                reply = "".join(p.text or "" for p in event.content.parts)
    except Exception:
        import traceback; traceback.print_exc()
        raise HTTPException(status_code=502, detail="Agent sedang bermasalah, coba lagi.")

    return {"session_id": sid, "reply": reply or "Maaf, saya tidak bisa menjawab itu."}
