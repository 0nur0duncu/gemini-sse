import os

from dotenv import load_dotenv
from fastapi import FastAPI, Request
from sse_starlette.sse import ServerSentEvent, EventSourceResponse
from openai import AsyncOpenAI, DefaultAioHttpClient

load_dotenv()

app = FastAPI()

client = AsyncOpenAI(
    api_key=os.getenv("GEMINI_API_KEY"),
    base_url="https://generativelanguage.googleapis.com/v1beta/openai/",
    http_client=DefaultAioHttpClient(),
)

async def stream_completion(request: Request, messages: list):
    stream = await client.chat.completions.create(
        model="gemini-2.5-flash-lite",
        messages=messages,
        stream=True
    )
    async for chunk in stream:
        # If client closes connection, stop sending events
        if await request.is_disconnected():
            break
        # Send the chunk to the client
        yield ServerSentEvent(chunk.model_dump_json())
        # Send [DONE] event if the chunk is the last one
        if chunk.choices[0].delta.content is None:
            yield ServerSentEvent('[DONE]')

@app.get('/')
async def message_stream(request: Request):
    messages=[
        {"role": "system", "content": "You are a helpful assistant."},
        {"role": "user", "content": "Bana uzun bir şiir yaz."}
    ]
    return EventSourceResponse(stream_completion(request, messages), media_type="text/event-stream")