from fastapi import FastAPI
from fastapi.responses import StreamingResponse
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from dotenv import load_dotenv
from openai import AzureOpenAI
import os

# Load environment variables
load_dotenv()

app = FastAPI(
    title="Legal Advisory Chatbot",
    description="Streaming Legal Assistant using Azure OpenAI",
    version="1.0.0"
)

# Enable CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# Azure OpenAI client
client = AzureOpenAI(
    api_key=os.getenv("AZURE_OPENAI_API_KEY"),
    azure_endpoint=os.getenv("AZURE_OPENAI_ENDPOINT"),
    api_version="2024-02-15-preview"
)

# System prompt
SYSTEM_PROMPT = """
You are a Legal Advisory Assistant.
Provide legal information only.
Do not give final legal advice.
Use simple language.
Always add a legal disclaimer at the end.
"""

# Request model
class ChatRequest(BaseModel):
    message: str

# Health check
@app.get("/")
def root():
    return {"status": "Legal Advisory Chatbot running"}

# Chat endpoint (Streaming)
@app.post("/chat")
async def chat(request: ChatRequest):

    user_message = request.message

    def stream_response():
        response = client.chat.completions.create(
            model=os.getenv("AZURE_OPENAI_DEPLOYMENT"),
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": user_message}
            ],
            temperature=0.3,
            stream=True
        )

        for chunk in response:
            if chunk.choices and chunk.choices[0].delta:
                content = chunk.choices[0].delta.content
                if content:
                    yield content

    return StreamingResponse(
        stream_response(),
        media_type="text/plain"
    )

from fastapi import Query
from fastapi.responses import StreamingResponse

@app.get("/ask")
async def ask(q: str = Query(..., description="User question")):

    def stream():
        response = client.chat.completions.create(
            model=os.getenv("AZURE_OPENAI_DEPLOYMENT"),
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": q}
            ],
            temperature=0.3,
            stream=True
        )

        for chunk in response:
            if chunk.choices and chunk.choices[0].delta:
                content = chunk.choices[0].delta.content
                if content:
                    yield content

    return StreamingResponse(
        stream(),
        media_type="text/plain; charset=utf-8"
    )
