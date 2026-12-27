import discord
import os
import asyncio
import traceback
import time

from dotenv import load_dotenv
from .rag import ask
from openai import APIStatusError, RateLimitError
from io import BytesIO
from pypdf import PdfReader
from pathlib import Path
from .db import save_doc, search, list_docs, delete_doc
from .attendance import csv_path, mark

load_dotenv()

MAX_PDF_BYTES = 10 * 1024 * 1024
last_ask: dict[int, float] = {}  # user id -> time of their last AI question

intents=discord.Intents.default()
intents.message_content = True
client = discord.Client(
    intents=intents,
    # AI output must never ping anyone; only the person being replied to
    allowed_mentions=discord.AllowedMentions(everyone=False, roles=False, users=False, replied_user=True),
)
HELP = """👋 Hi! I'm {bot}. Mention me with a question and I'll answer, using this server's saved documents when they're relevant.

**Commands**
• `docs`: list saved documents
• `save` + attach PDF(s): save documents *(admins)*
• `delete <doc_name>`: delete a saved document *(admins)*
• `mark attendance`: Mark attendance*
• `help`: show this message"""

@client.event
async def on_ready():
    print(f"Logged in as {client.user}")

@client.event
async def on_error(event: str, *args, **kwargs):
    traceback.print_exc()  # overriding on_error hides the default traceback, so print it ourselves
    if event == "on_message":
        await args[0].reply("Sorry, something went wrong. Please try again later.")

@client.event
async def on_guild_join(guild: discord.Guild):
    # system_channel is the server's "welcome messages" channel; some servers turn it off
    if guild.system_channel:
        await guild.system_channel.send(HELP.format(bot=client.user.mention))

def read_pdf(data: bytes) -> str:
    return "\n".join(page.extract_text() or "" for page in PdfReader(BytesIO(data)).pages)

@client.event
async def on_message(message: discord.Message):
    if message.author.bot or message.guild is None:
        return 
    print(f"{message.channel} {message.author} : {message.content}")
    if client.user not in message.mentions:
        return
    print(f"{message.channel} {message.author} : {message.content}")
    question = message.content.replace(client.user.mention, "").strip()
    if not message.attachments and question.lower() in ("", "help", "hi", "hello"):
        await message.reply(HELP.format(bot=client.user.mention))
        return
    pdfs = {}
    for file in message.attachments:
        if file.filename.lower().endswith(".pdf"):
            if file.size > MAX_PDF_BYTES:
                await message.reply(f"{file.filename} is too big (max 10 MB).")
                return
            pdfs[Path(file.filename).stem] = await asyncio.to_thread(read_pdf, await file.read())

    if question.lower() == "save":
        if not message.author.guild_permissions.manage_guild:
            await message.reply("Only admins can save documents.")
            return 
        saved = []
        for name, text in pdfs.items():
            if text.strip():
                count = await asyncio.to_thread(save_doc, message.guild.id, name, text)
                saved.append(f"{name} ({count} chunks)")
        await message.reply(f"Saved: {', '.join(saved)}" if saved else "Attach a PDF with readable text to save.")
        return 

    if question.lower() == "mark attendance":
        marked = mark(message.guild.id, message.author.id, message.author.name)
        await message.reply("Attendance marked for today ✅" if marked else "You already marked attendance today.")
        return

    if question.lower() == "download attendance":
        if not message.author.guild_permissions.manage_guild:
            await message.reply("Only admins can download attendance.")
            return 
        path = csv_path(message.guild.id)
        if not path.exists():
            await message.reply("No attendance recorded yet.")
            return 
        try:
            sent = await message.author.send(file=discord.File(BytesIO(path.read_bytes()), filename="attendance.csv"))
        except discord.Forbidden:
            await message.reply("I couldn't DM you. Allow direct message for this server and try again.")
            return
        await message.reply(f"I've sent you the attendance file by DM: {sent.jump_url}")
        return 
    
    if question.lower() == "docs":
        names = list_docs(message.guild.id)
        await message.reply("Saved docs:\n" + "\n".join(f"- {n}" for n in names) if names else "No saved docs yet.")
        return 
    if question.lower().startswith("delete "):
        if not message.author.guild_permissions.manage_guild:
            await message.reply("Only admins can delete documents.")
            return 
        name = question[len("delete "):].strip()
        count = await asyncio.to_thread(delete_doc, message.guild.id, name)
        await message.reply(f"Deleted {name} ({count} chunks)." if count else f"No saved doc named `{name}`. Use `docs` to see names.")
        return 
    now = time.monotonic()
    if now - last_ask.get(message.author.id, 0) < 10:
        await message.reply("Please wait a few seconds between questions.")
        return
    last_ask[message.author.id] = now
    content = "\n\n".join(pdfs.values()) or await asyncio.to_thread(search, message.guild.id, question)
    async with message.channel.typing():
        try:
            answer = await ask(question, content)
        except RateLimitError:
            answer = "I'm getting too many requests right now. Try again in a minute."
        except APIStatusError as e:
            if e.status_code != 402:
                raise  # let on_error handle everything else
            answer = "My AI budget for now is used up. Please let an admin know."  
    answer = answer or "Sorry, I don't know the answer to that."  # model sometimes returns empty/None instead of saying so
    await message.reply(answer[:2000])
    
def run():
    client.run(os.environ["DISCORD_TOKEN"])

