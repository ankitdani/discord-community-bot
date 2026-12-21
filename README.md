# Discord Community Bot

## Limits

### Asking questions
- The bot only answers when it is **mentioned** (`@community-bot ...`), and only in servers, not in DMs.
- Each user can ask the AI **one question every 10 seconds**. Commands (`help`, `docs`, `save`, `delete`) are not limited. The cooldown resets when the bot restarts.
- Answers longer than **2,000 characters** are cut off (Discord's message limit).
- The bot does not remember earlier messages; every question is answered on its own.
- AI answers can be wrong. For questions about the community, the bot uses saved documents when they are relevant and otherwise answers from general knowledge.

### PDFs
- Only **PDF** files are read; other attachments are ignored.
- Maximum size is **10 MB** per PDF.
- Scanned PDFs (images of pages) have no readable text and cannot be used.
- A PDF attached to a question is used for that question only. Only its first **30,000 characters** are sent to the AI.

### Saved documents
- Only members with the **Manage Server** permission can `save` and `delete` documents. Anyone can list them with `docs`.
- Documents are kept separately for each server.
- Saving a PDF with the same file name as a saved document replaces it.
- To answer a question, the bot uses only the **5 most relevant passages** (about 800 characters each) from the saved documents, not the whole documents. Answers that need information spread across many places may be incomplete.

### Cost
- Every AI question uses OpenRouter credit. The API key has a credit limit; when it is reached, the bot replies that its AI budget is used up until an admin adds more.

### Running the bot
- Run **only one copy** of the bot at a time. Every running copy replies to every message.
- Start the bot from the project folder. Saved documents are stored in `chroma/` relative to the current folder.
