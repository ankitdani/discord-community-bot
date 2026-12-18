from dotenv import load_dotenv
from openai import OpenAI
import os
import discord

load_dotenv()

client = OpenAI(
    base_url="https://openrouter.ai/api/v1",
    api_key=os.environ["OPEN_ROUTER_API_KEY"]
)

response = client.chat.completions.create(
    model="google/gemma-4-26b-a4b-it:free",
    messages=[
        {"role":"system", "content": "You are a helpful assistant for a Discord community."},
        {"role":"user", "content": "Hello. Who are you?"}
    ]
)
print(response.choices[0].message.content)
