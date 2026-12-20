import chromadb

db = chromadb.PersistentClient(path="chroma")

chunks = db.get_or_create_collection("chunks")

def save_doc(guild_id: int, name: str, text: str) -> int:
    size, overlap = 800, 150
    pieces = []
    for i in range(0, len(text), size - overlap):
        pieces.append(text[i : i + size])
    meta = {"guild_id": str(guild_id), "source": name}
    chunks.delete(
        where={"$and": [{"guild_id": meta["guild_id"]}, {"source": name}]}
    )
    chunks.add(
        ids=[f"{guild_id}-{name}-{i}" for i in range(len(pieces))],
        documents=pieces,
        metadatas=[meta] * len(pieces)
    )
    return len(pieces)
