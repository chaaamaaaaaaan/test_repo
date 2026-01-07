"""
Vector database indexing using ChromaDB and OpenAI embeddings.
"""

import os
from typing import List, Dict, Any, Optional
from datetime import datetime
import yaml
from dotenv import load_dotenv
import chromadb
from chromadb.config import Settings
from openai import OpenAI


class NoteIndexer:
    """Manages semantic search indexing for digitized notes using ChromaDB."""

    def __init__(self, config_path: str = "config.yaml"):
        """Initialize the indexer with ChromaDB and OpenAI embeddings."""
        load_dotenv()

        # Load configuration
        with open(config_path, 'r', encoding='utf-8') as f:
            self.config = yaml.safe_load(f)

        # Initialize OpenAI client
        api_key = os.getenv("OPENAI_API_KEY")
        if not api_key:
            raise ValueError("OPENAI_API_KEY not found in environment variables")

        self.openai_client = OpenAI(api_key=api_key)
        self.embedding_model = self.config['models']['embedding']

        # Initialize ChromaDB
        db_path = self.config['paths']['db']
        self.chroma_client = chromadb.PersistentClient(
            path=db_path,
            settings=Settings(anonymized_telemetry=False)
        )

        # Get or create collection
        self.collection = self.chroma_client.get_or_create_collection(
            name="digitized_notes",
            metadata={"description": "Handwritten notes digitized with Gemini"}
        )

        self.top_k = self.config['search']['top_k']
        self.similarity_threshold = self.config['search']['similarity_threshold']

    def _generate_embedding(self, text: str) -> List[float]:
        """Generate embedding vector for text using OpenAI."""
        try:
            response = self.openai_client.embeddings.create(
                model=self.embedding_model,
                input=text
            )
            return response.data[0].embedding
        except Exception as e:
            raise RuntimeError(f"Failed to generate embedding: {e}")

    def add_note(
        self,
        markdown_text: str,
        metadata: Optional[Dict[str, Any]] = None
    ) -> str:
        """
        Add a digitized note to the vector database.

        Args:
            markdown_text: The Markdown content to index
            metadata: Additional metadata (source_image, date, tags, etc.)

        Returns:
            Document ID
        """
        if not markdown_text or not markdown_text.strip():
            raise ValueError("Cannot index empty content")

        # Generate unique ID
        doc_id = f"note_{datetime.now().strftime('%Y%m%d_%H%M%S_%f')}"

        # Prepare metadata
        meta = metadata or {}
        meta['indexed_at'] = datetime.now().isoformat()
        meta['content_length'] = len(markdown_text)

        # Extract preview (first 200 chars)
        preview = markdown_text[:200].replace('\n', ' ')
        if len(markdown_text) > 200:
            preview += "..."
        meta['preview'] = preview

        # Generate embedding
        embedding = self._generate_embedding(markdown_text)

        # Add to ChromaDB
        self.collection.add(
            ids=[doc_id],
            embeddings=[embedding],
            documents=[markdown_text],
            metadatas=[meta]
        )

        return doc_id

    def search_notes(
        self,
        query_text: str,
        top_k: Optional[int] = None,
        filter_metadata: Optional[Dict[str, Any]] = None
    ) -> List[Dict[str, Any]]:
        """
        Search for similar notes using semantic search.

        Args:
            query_text: The search query
            top_k: Number of results to return (default from config)
            filter_metadata: Optional metadata filters

        Returns:
            List of results with content, metadata, and similarity scores
        """
        if not query_text or not query_text.strip():
            raise ValueError("Query cannot be empty")

        k = top_k or self.top_k

        # Generate query embedding
        query_embedding = self._generate_embedding(query_text)

        # Search ChromaDB
        results = self.collection.query(
            query_embeddings=[query_embedding],
            n_results=k,
            where=filter_metadata,
            include=['documents', 'metadatas', 'distances']
        )

        # Format results
        formatted_results = []
        if results['ids'] and results['ids'][0]:
            for i in range(len(results['ids'][0])):
                # Convert distance to similarity score (1 - normalized_distance)
                distance = results['distances'][0][i]
                similarity = 1.0 / (1.0 + distance)  # Convert L2 distance to similarity

                result = {
                    'id': results['ids'][0][i],
                    'content': results['documents'][0][i],
                    'metadata': results['metadatas'][0][i],
                    'similarity': similarity,
                    'distance': distance
                }

                # Filter by similarity threshold
                if similarity >= self.similarity_threshold:
                    formatted_results.append(result)

        return formatted_results

    def get_note_by_id(self, doc_id: str) -> Optional[Dict[str, Any]]:
        """Retrieve a specific note by ID."""
        try:
            results = self.collection.get(
                ids=[doc_id],
                include=['documents', 'metadatas']
            )

            if results['ids']:
                return {
                    'id': results['ids'][0],
                    'content': results['documents'][0],
                    'metadata': results['metadatas'][0]
                }
            return None
        except Exception as e:
            print(f"Error retrieving note: {e}")
            return None

    def delete_note(self, doc_id: str) -> bool:
        """Delete a note from the database."""
        try:
            self.collection.delete(ids=[doc_id])
            return True
        except Exception as e:
            print(f"Error deleting note: {e}")
            return False

    def get_all_notes(self) -> List[Dict[str, Any]]:
        """Retrieve all indexed notes."""
        try:
            results = self.collection.get(
                include=['documents', 'metadatas']
            )

            notes = []
            if results['ids']:
                for i in range(len(results['ids'])):
                    notes.append({
                        'id': results['ids'][i],
                        'content': results['documents'][i],
                        'metadata': results['metadatas'][i]
                    })
            return notes
        except Exception as e:
            print(f"Error retrieving notes: {e}")
            return []

    def get_stats(self) -> Dict[str, Any]:
        """Get database statistics."""
        try:
            count = self.collection.count()
            return {
                'total_notes': count,
                'collection_name': self.collection.name,
                'embedding_model': self.embedding_model
            }
        except Exception as e:
            return {'error': str(e)}

    def rebuild_index(self):
        """Clear and rebuild the entire index."""
        # Delete collection
        self.chroma_client.delete_collection("digitized_notes")

        # Recreate collection
        self.collection = self.chroma_client.get_or_create_collection(
            name="digitized_notes",
            metadata={"description": "Handwritten notes digitized with Gemini"}
        )


def main():
    """Test the indexer."""
    indexer = NoteIndexer()

    # Test data
    sample_note = """# Calculus Notes

## Derivative of x²

$$\\frac{d}{dx}(x^2) = 2x$$

This is a fundamental rule in calculus.
"""

    # Add note
    print("Adding sample note...")
    doc_id = indexer.add_note(
        sample_note,
        metadata={"source_image": "test.jpg", "topic": "calculus"}
    )
    print(f"Added note with ID: {doc_id}")

    # Search
    print("\nSearching for 'derivative'...")
    results = indexer.search_notes("derivative calculus")

    for result in results:
        print(f"\nID: {result['id']}")
        print(f"Similarity: {result['similarity']:.4f}")
        print(f"Preview: {result['metadata'].get('preview', 'N/A')}")

    # Stats
    print("\nDatabase Stats:")
    stats = indexer.get_stats()
    for key, value in stats.items():
        print(f"{key}: {value}")


if __name__ == "__main__":
    main()
