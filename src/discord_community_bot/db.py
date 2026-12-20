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

def search(guild_id: int, question: str, k: int = 5):
    result = chunks.query(query_texts=[question], n_results=k, where={"guild_id": str(guild_id)})
    return "\n\n".join(
        f"[{meta['source']}]\n{doc}" for doc, meta in zip(result["documents"][0], result["metadatas"][0])
    )

def list_docs(guild_id: int) -> list[str]:
    metas = chunks.get(where={"guild_id": str(guild_id)}, include=["metadatas"])["metadatas"]
    return sorted({m["source"] for m in metas})

def delete_doc(guild_id: int, name: str) -> int:
    where = {"$and": [{"guild_id": str(guild_id)}, {"source": name}]}
    ids = chunks.get(where=where, include=[])["ids"]
    if ids:
        chunks.delete(ids=ids)
    return len(ids)
