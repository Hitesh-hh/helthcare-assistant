"""
Enhanced Medical Retriever
Combines local dataset with real medical APIs for comprehensive medical knowledge.
"""

import logging
from typing import List, Dict, Optional
from .smart_retriever import MedicalSmartRetriever
from .medical_api_integration import MedicalAPIIntegration
from sentence_transformers import CrossEncoder
import numpy as np

logger = logging.getLogger(__name__)

class EnhancedMedicalRetriever:
    """Enhanced retriever that combines local data with real medical APIs"""
    
    def __init__(self, 
                 index_path: str,
                 metadata_path: str,
                 embedding_model: str = "all-MiniLM-L6-v2",
                 rerank_model: str = "cross-encoder/ms-marco-MiniLM-L-6-v2"):
        
        # Initialize local retriever
        self.local_retriever = MedicalSmartRetriever(
            index_path, metadata_path, embedding_model, rerank_model
        )
        
        # Initialize API integration
        self.api_integration = MedicalAPIIntegration()
        
        # Initialize reranker
        self.reranker = CrossEncoder(rerank_model)
        
        self.initialized = False
    
    def initialize(self):
        """Initialize all components"""
        if not self.initialized:
            logger.info("Initializing Enhanced Medical Retriever...")
            self.local_retriever.initialize_models()
            self.initialized = True
            logger.info("Enhanced Medical Retriever initialized successfully!")
    
    def search_comprehensive(self, query: str, max_results: int = 10) -> List[Dict]:
        """Search both local dataset and medical APIs"""
        if not self.initialized:
            self.initialize()
        
        all_results = []
        
        # Search local dataset
        logger.info("Searching local medical dataset...")
        local_results = self.local_retriever.smart_retrieve(query, k=max_results//2)
        all_results.extend(local_results)
        
        # Search medical APIs
        logger.info("Searching medical APIs...")
        api_results = self.api_integration.search_medical_apis(query, max_results//2)
        
        # Convert API results to standard format
        for result in api_results:
            standard_result = {
                'question': result.get('title', ''),
                'answer': result.get('abstract', ''),
                'source': result.get('source', 'API'),
                'url': result.get('url', ''),
                'similarity_score': 0.5,  # Default score for API results
                'api_result': True
            }
            all_results.append(standard_result)
        
        # Rerank all results together
        if all_results:
            reranked_results = self._rerank_all_results(query, all_results)
            return reranked_results[:max_results]
        
        return []
    
    def _rerank_all_results(self, query: str, results: List[Dict]) -> List[Dict]:
        """Rerank combined local and API results"""
        try:
            # Prepare pairs for reranking
            pairs = []
            for result in results:
                answer_text = result.get('answer', '')
                if answer_text:
                    pairs.append((query, answer_text))
                else:
                    pairs.append((query, result.get('question', '')))
            
            # Get reranking scores
            if pairs:
                scores = self.reranker.predict(pairs)
                
                # Add rerank scores to results
                for result, score in zip(results, scores):
                    result['rerank_score'] = float(score)
                
                # Sort by rerank score
                reranked = sorted(results, key=lambda x: x.get('rerank_score', -10), reverse=True)
                return reranked
            
        except Exception as e:
            logger.error(f"Reranking error: {e}")
            return results
        
        return results
    
    def get_medical_definition(self, term: str) -> Optional[Dict]:
        """Get medical definition from APIs"""
        if not self.initialized:
            self.initialize()
        
        return self.api_integration.get_medical_definition(term)
    
    def search_specific_condition(self, condition: str, query_type: str = "treatment") -> List[Dict]:
        """Search for specific medical conditions"""
        if not self.initialized:
            self.initialize()
        
        # Create specific queries based on type
        query_templates = {
            "treatment": f"treatment for {condition}",
            "symptoms": f"symptoms of {condition}",
            "causes": f"causes of {condition}",
            "diagnosis": f"diagnosis of {condition}",
            "prevention": f"prevention of {condition}"
        }
        
        query = query_templates.get(query_type, f"{condition} {query_type}")
        
        return self.search_comprehensive(query, max_results=8)
    
    def display_enhanced_results(self, results: List[Dict], max_items: int = 5, max_length: int = 100):
        """Display results with enhanced formatting"""
        print(f"\n🔍 Enhanced Medical Search Results (top {min(max_items, len(results))}):")
        print("=" * 70)
        
        for i, item in enumerate(results[:max_items], 1):
            question = item.get('question', 'No question')
            answer = item.get('answer', 'No answer')
            source = item.get('source', 'Unknown')
            url = item.get('url', 'No URL')
            
            # Truncate for display
            question = (question[:max_length] + '...') if len(question) > max_length else question
            answer = (answer[:max_length] + '...') if len(answer) > max_length else answer
            
            # Add source indicator
            source_icon = "🌐" if item.get('api_result', False) else "📚"
            
            print(f"{i}. {source_icon} {question}")
            print(f"   💡 {answer}")
            print(f"   📊 Source: {source}")
            print(f"   🔗 {url}")
            print(f"   📈 Score: {item.get('rerank_score', 0):.3f}")
            print()
    
    def get_source_attribution(self, results: List[Dict], max_sources: int = 5) -> List[Dict]:
        """Get enhanced source attribution"""
        sources = []
        for i, item in enumerate(results[:max_sources], 1):
            source_info = {
                'rank': i,
                'title': item.get('question', '')[:80] + ('...' if len(item.get('question', '')) > 80 else ''),
                'url': item.get('url', 'N/A'),
                'source': item.get('source', 'Unknown'),
                'similarity_score': item.get('similarity_score', 0),
                'rerank_score': item.get('rerank_score', 0),
                'is_api_result': item.get('api_result', False)
            }
            sources.append(source_info)
        return sources

if __name__ == "__main__":
    # Test the enhanced retriever
    retriever = EnhancedMedicalRetriever(
        index_path="data/faiss.index",
        metadata_path="data/metadata.pkl"
    )
    
    # Test search
    results = retriever.search_comprehensive("stomach ulcer treatment", max_results=8)
    retriever.display_enhanced_results(results)
