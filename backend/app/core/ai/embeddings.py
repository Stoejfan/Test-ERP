import litellm


class EmbeddingService:
    """Service for generating text embeddings using litellm."""

    def __init__(self, model: str = "text-embedding-3-small"):
        self.model = model

    async def generate(self, text: str) -> list[float]:
        """Generate an embedding for a single text string."""
        response = await litellm.aembedding(model=self.model, input=[text])
        return response.data[0]["embedding"]

    async def generate_batch(self, texts: list[str]) -> list[list[float]]:
        """Generate embeddings for a batch of text strings."""
        response = await litellm.aembedding(model=self.model, input=texts)
        return [item["embedding"] for item in response.data]


embedding_service = EmbeddingService()
