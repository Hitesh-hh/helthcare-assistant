"""
Smart Retriever - Intelligent retrieval and reranking for medical queries
"""

import faiss
import pickle
import numpy as np
from sentence_transformers import SentenceTransformer, CrossEncoder
from typing import List, Dict, Tuple
import logging

logger = logging.getLogger(__name__)

class MedicalSmartRetriever:
    """Advanced retrieval system with semantic reranking for medical queries"""
    
    def __init__(self, 
                 index_path: str,
                 metadata_path: str,
                 embedding_model: str = "all-MiniLM-L6-v2",
                 rerank_model: str = "cross-encoder/ms-marco-MiniLM-L-6-v2"):
        self.index_path = index_path
        self.metadata_path = metadata_path
        self.embedding_model_name = embedding_model
        self.rerank_model_name = rerank_model
        
        self.index = None
        self.metadata = None
        self.embedding_model = None
        self.reranker = None
        
    def initialize_models(self):
        """Load all required models and data"""
        logger.info("Initializing retrieval models...")
        
        # Load FAISS index and metadata
        self.index = faiss.read_index(self.index_path)
        with open(self.metadata_path, "rb") as f:
            self.metadata = pickle.load(f)
        logger.info(f"Loaded FAISS index with {self.index.ntotal} vectors")
        
        # Load embedding model
        self.embedding_model = SentenceTransformer(self.embedding_model_name)
        logger.info(f"Loaded embedding model: {self.embedding_model_name}")
        
        # Load reranking model
        self.reranker = CrossEncoder(self.rerank_model_name)
        logger.info(f"Loaded reranking model: {self.rerank_model_name}")
    
    def retrieve_candidates(self, query: str, k: int = 10) -> List[Dict]:
        """Retrieve top-k candidates using FAISS similarity search"""
        if self.index is None or self.embedding_model is None:
            self.initialize_models()
        
        # Encode query
        query_embedding = self.embedding_model.encode([query], normalize_embeddings=True)
        
        # Search FAISS index
        scores, indices = self.index.search(
            np.array(query_embedding, dtype=np.float32), k
        )
        
        # Prepare results
        results = []
        for idx, score in zip(indices[0], scores[0]):
            item = self.metadata[idx].copy()
            item['similarity_score'] = float(score)
            results.append(item)
        
        logger.info(f"Retrieved {len(results)} candidates for query")
        return results
    
    def rerank_candidates(self, query: str, candidates: List[Dict]) -> List[Dict]:
        """Rerank candidates using cross-encoder for better semantic relevance"""
        if self.reranker is None:
            self.initialize_models()
        
        # Prepare query-answer pairs for reranking
        pairs = [(query, item['answer']) for item in candidates]
        
        # Get reranking scores
        rerank_scores = self.reranker.predict(pairs)
        
        # Add rerank scores to candidates
        for item, score in zip(candidates, rerank_scores):
            item['rerank_score'] = float(score)
        
        # Sort by rerank score
        reranked = sorted(candidates, key=lambda x: x['rerank_score'], reverse=True)
        
        logger.info(f"Reranked {len(reranked)} candidates")
        return reranked
    
    def smart_retrieve(self, query: str, k: int = 10) -> List[Dict]:
        """Complete retrieval pipeline: retrieve + rerank"""
        # Step 1: Retrieve candidates
        candidates = self.retrieve_candidates(query, k)
        
        # Step 2: Rerank for better relevance
        reranked = self.rerank_candidates(query, candidates)
        
        # Step 3: Filter out very low relevance results
        filtered_results = []
        for item in reranked:
            # Only include results with reasonable similarity scores
            if item.get('similarity_score', 0) > 0.1 or item.get('rerank_score', -10) > -5:
                filtered_results.append(item)
        
        # If no good results, return the best available
        if not filtered_results and reranked:
            filtered_results = [reranked[0]]  # At least return the best match
        
        return filtered_results
    
    def display_results(self, results: List[Dict], max_items: int = 3, max_length: int = 80):
        """Display retrieved results in a readable format"""
        print(f"\n🔍 Retrieved Medical Documents (top {min(max_items, len(results))}):")
        print("=" * 60)
        
        for i, item in enumerate(results[:max_items], 1):
            question = item['question'].replace('\n', ' ').strip()
            answer = item['answer'].replace('\n', ' ').strip()
            
            # Truncate for display
            question = (question[:max_length] + '...') if len(question) > max_length else question
            answer = (answer[:max_length] + '...') if len(answer) > max_length else answer
            
            print(f"{i}. ❓ {question}")
            print(f"   💡 {answer}")
            print(f"   📊 Similarity: {item.get('similarity_score', 0):.3f} | Rerank: {item.get('rerank_score', 0):.3f}")
            print()
    
    def get_source_attribution(self, results: List[Dict], max_sources: int = 3) -> List[Dict]:
        """Extract source attribution information"""
        sources = []
        for i, item in enumerate(results[:max_sources], 1):
            source_info = {
                'rank': i,
                'title': item.get('question', '')[:60] + ('...' if len(item.get('question', '')) > 60 else ''),
                'url': item.get('url', 'N/A'),
                'source': item.get('source', 'Unknown'),
                'similarity_score': item.get('similarity_score', 0),
                'rerank_score': item.get('rerank_score', 0)
            }
            sources.append(source_info)
        return sources

if __name__ == "__main__":
    # Test the retriever with generic query
    retriever = MedicalSmartRetriever(
        index_path="data/faiss.index",
        metadata_path="data/metadata.pkl"
    )
    
    test_query = "What are the common symptoms?"
    results = retriever.smart_retrieve(test_query, k=5)
    retriever.display_results(results)
