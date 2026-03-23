import json

from fastapi import APIRouter, Depends
from fastapi.responses import StreamingResponse
from pydantic import BaseModel
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.ai.nl_router import nl_router
from app.core.auth.dependencies import get_current_user
from app.core.auth.models import User
from app.core.auth.service import get_user_permissions
from app.database import get_db

router = APIRouter(tags=["ai"])


class ChatRequest(BaseModel):
    message: str
    module_context: str | None = None
    conversation_id: str | None = None


@router.post("/chat")
async def chat(
    request: ChatRequest,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    permissions = await get_user_permissions(db, current_user.id)

    async def generate():
        async for chunk in nl_router.process(
            user_message=request.message,
            user_id=str(current_user.id),
            user_permissions=permissions,
            db=db,
        ):
            yield f"data: {json.dumps({'content': chunk})}\n\n"
        yield "data: [DONE]\n\n"

    return StreamingResponse(generate(), media_type="text/event-stream")
