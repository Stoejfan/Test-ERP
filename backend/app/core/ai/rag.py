from sqlalchemy import text

from app.core.ai.embeddings import embedding_service


class RAGPipeline:
    """Retrieval-Augmented Generation using pgvector."""

    async def retrieve(
        self,
        query: str,
        db,
        top_k: int = 5,
        source_type: str | None = None,
    ) -> list[dict]:
        """Retrieve relevant documents for a query."""
        query_embedding = await embedding_service.generate(query)

        sql = """
            SELECT source_type, source_id, metadata,
                   1 - (embedding <=> :embedding::vector) as similarity
            FROM ai_embeddings
            WHERE 1=1
        """
        params = {"embedding": str(query_embedding)}

        if source_type:
            sql += " AND source_type = :source_type"
            params["source_type"] = source_type

        sql += " ORDER BY embedding <=> :embedding::vector LIMIT :top_k"
        params["top_k"] = top_k

        result = await db.execute(text(sql), params)
        rows = result.fetchall()
        return [
            {
                "source_type": r[0],
                "source_id": str(r[1]),
                "metadata": r[2],
                "similarity": r[3],
            }
            for r in rows
        ]

    async def store(
        self,
        source_type: str,
        source_id: str,
        content: str,
        metadata: dict,
        db,
    ):
        """Store an embedding for a piece of content."""
        embedding = await embedding_service.generate(content)

        sql = """
            INSERT INTO ai_embeddings (id, source_type, source_id, embedding, metadata)
            VALUES (gen_random_uuid(), :source_type, :source_id, :embedding::vector, :metadata::jsonb)
            ON CONFLICT (source_type, source_id) DO UPDATE SET
                embedding = :embedding::vector, metadata = :metadata::jsonb
        """
        await db.execute(
            text(sql),
            {
                "source_type": source_type,
                "source_id": source_id,
                "embedding": str(embedding),
                "metadata": str(metadata),
            },
        )
        await db.commit()


rag_pipeline = RAGPipeline()
