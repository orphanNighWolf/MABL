from qdrant_client import QdrantClient
from qdrant_client.http import models
from backend.app.config import settings

COLLECTION_NAME = "company_knowledge"

def get_qdrant_client() -> QdrantClient:
    return QdrantClient(url=settings.QDRANT_URL)

def init_vector_db():
    # Attempt connection and verification
    client = get_qdrant_client()
    # add() will handle collection creation on the fly, but we can verify connection here
    try:
        client.get_collections()
        print("Successfully connected to Qdrant Vector DB.")
    except Exception as e:
        print(f"Warning: Qdrant connection failed: {e}. Ensure docker-compose is running.")

def index_document_chunks(ticker: str, document_name: str, chunks: list[str]):
    client = get_qdrant_client()
    metadata = [{"ticker": ticker.upper(), "document_name": document_name} for _ in chunks]
    # client.add automatically creates collection and generates embeddings via fastembed
    client.add(
        collection_name=COLLECTION_NAME,
        documents=chunks,
        metadata=metadata
    )

def search_company_knowledge(ticker: str, query: str, limit: int = 5):
    client = get_qdrant_client()
    
    # Build filter condition to narrow search to the specified ticker
    filter_condition = models.Filter(
        must=[
            models.FieldCondition(
                key="ticker",
                match=models.MatchValue(value=ticker.upper())
            )
        ]
    )
    
    results = client.query(
        collection_name=COLLECTION_NAME,
        query_text=query,
        query_filter=filter_condition,
        limit=limit
    )
    
    return [
        {
            "id": res.id,
            "text": res.document,
            "score": res.score,
            "metadata": res.metadata
        }
        for res in results
    ]
