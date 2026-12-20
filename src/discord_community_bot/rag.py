from dotenv import load_dotenv
from openai import AsyncOpenAI
import os
import discord

load_dotenv()

client = AsyncOpenAI(
    base_url="https://openrouter.ai/api/v1",
    api_key=os.environ["OPEN_ROUTER_API_KEY"]
)

async def greetings():
    response = await client.chat.completions.create(
        model=os.environ["LLM_MODEL"],
        messages=[
            {"role":"system", "content": "You are a helpful assistant for a Discord community."},
            {"role":"user", "content": "Hello. Who are you?"}
        ]
    )
    print(response.choices[0].message.content)

async def ask(question: str, content: str = "") -> str:
    system = "You are a helpful assistant for a Discord community."
    if content:
        system += (
                    " Use the content below if it helps answer the question."
                    " If the question is about this community or its documents and the content doesn't answer it, say you don't know."
                    " Otherwise answer from general knowledge and don't mention the content."
                )        
        question = f"Content: {content[:30000]} \n Question: {question}"
    response = await client.chat.completions.create(
    model=os.environ["LLM_MODEL"],
    messages=[
            {"role":"system", "content": system},
            {"role":"user", "content": question}
        ]
    )
    return response.choices[0].message.content
