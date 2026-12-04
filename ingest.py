
import chromadb
from fastembed import TextEmbedding

EMBEDDING_MODEL = "sentence-transformers/all-MiniLM-L6-v2"

print("Loading knowledge base...")

with open("knowledge_base/kalam_data.txt", "r", encoding="utf-8") as f:
    full_text = f.read()

if not full_text.strip():
    raise ValueError("Knowledge base is empty!")

print(f"Loaded {len(full_text):,} characters")


def split_into_chunks(text, chunk_size=300, overlap=50):
    words = text.split()
    chunks = []

    step = chunk_size - overlap

    for i in range(0, len(words), step):
        chunk = " ".join(words[i:i + chunk_size])
        if chunk:
            chunks.append(chunk)

    return chunks


print("Splitting text into chunks...")

chunks = split_into_chunks(full_text)

print(f"Created {len(chunks):,} chunks")

print("Loading lightweight ONNX embedding model...")

model = TextEmbedding(
    model_name=EMBEDDING_MODEL,
    threads=1
)

print("Connecting to ChromaDB...")

client = chromadb.PersistentClient(path="./chroma_db")

# Rebuild the collection using the same embedding model
try:
    client.delete_collection("kalam_knowledge")
except Exception:
    pass

collection = client.create_collection(
    name="kalam_knowledge",
    metadata={"hnsw:space": "cosine"}
)

print("Generating and storing embeddings...")

batch_size = 32
total_batches = (len(chunks) + batch_size - 1) // batch_size

for i in range(0, len(chunks), batch_size):
    batch = chunks[i:i + batch_size]

    embeddings = [
        vector.tolist()
        for vector in model.embed(batch, batch_size=batch_size)
    ]

    ids = [
        f"chunk_{j}"
        for j in range(i, i + len(batch))
    ]

    collection.add(
        documents=batch,
        embeddings=embeddings,
        ids=ids
    )

    batch_number = (i // batch_size) + 1
    print(f"Batch {batch_number}/{total_batches} completed")

print("\nIngestion complete!")
print(f"Total chunks stored: {collection.count()}")
print("ChromaDB collection: kalam_knowledge")
