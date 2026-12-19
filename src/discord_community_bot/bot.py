import discord
import os

from dotenv import load_dotenv
from .rag import ask
from openai import RateLimitError
from io import BytesIO
from pypdf import PdfReader

load_dotenv()

intents=discord.Intents.default()
intents.message_content = True
client = discord.Client(intents=intents)

@client.event
async def on_ready():
    print(f"Logged in as {client.user}")

@client.event
async def on_message(message: discord.Message):
    if message.author.bot:
        return 
    print(f"{message.channel} {message.author} : {message.content}")
    if client.user in message.mentions:
        question = message.content.replace(client.user.mention, "").strip()
        content = ""
        for file in message.attachments:
            if file.filename.lower().endswith(".pdf"):
                pdf = PdfReader(BytesIO(await file.read()))
                content += "\n".join(page.extract_text() or "" for page in pdf.pages)
        async with message.channel.typing():
            try:
                answer = await ask(question, content)
            except RateLimitError:
                answer = "I'm getting too many requests right now. Try again in a minute."
        await message.reply(answer[:2000])


def run():
    client.run(os.environ["DISCORD_TOKEN"])

