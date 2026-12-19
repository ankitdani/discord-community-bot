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
        system += "Answer only from the provided content. If the answer isn't there, say so."
        question = f"Content: {content[:30000]} \n Question: {question}"
    response = await client.chat.completions.create(
    model=os.environ["LLM_MODEL"],
    messages=[
            {"role":"system", "content": system},
            {"role":"user", "content": question}
        ]
    )
    return response.choices[0].message.content
