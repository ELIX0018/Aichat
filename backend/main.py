from fastapi import FastAPI, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse
from pydantic import BaseModel
from typing import Optional, Dict, Any
import json

from config import settings
from utils.crypto import encrypt, decrypt
from services.chat_service import ChatService

app = FastAPI(
    title=settings.APP_NAME,
    version="1.0.0",
    debug=settings.DEBUG
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class ChatRequest(BaseModel):
    encrypted_data: str

@app.get("/")
async def root():
    return {"message": "AI Chat Proxy API", "version": "1.0.0"}

@app.get("/health")
async def health_check():
    return {"status": "healthy"}

@app.post("/api/chat")
async def chat(request: ChatRequest):
    try:
        async def generate():
            async for chunk in ChatService.chat_completion(request.encrypted_data):
                yield f"data: {json.dumps(chunk)}\n\n"
        
        return StreamingResponse(
            generate(),
            media_type="text/event-stream"
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/test-encryption")
async def test_encryption(request: ChatRequest):
    try:
        decrypted = decrypt(request.encrypted_data)
        re_encrypted = encrypt(decrypted)
        return {
            "success": True,
            "decrypted": decrypted,
            "re_encrypted": re_encrypted
        }
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"加密测试失败: {str(e)}")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=settings.DEBUG
    )
