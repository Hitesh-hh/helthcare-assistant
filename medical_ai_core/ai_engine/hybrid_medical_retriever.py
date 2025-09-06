"""
Hybrid Medical Retriever
Combines online APIs with offline knowledge for comprehensive medical information.
"""

import logging
from typing import List, Dict, Optional
from .enhanced_medical_retriever import EnhancedMedicalRetriever
from .offline_medical_retriever import OfflineMedicalRetriever

logger = logging.getLogger(__name__)

class HybridMedicalRetriever:
    """Hybrid retriever that combines online APIs with offline knowledge"""
    
    def __init__(self, 
                 index_path: str,
                 metadata_path: str,
                 embedding_model: str = "all-MiniLM-L6-v2",
                 rerank_model: str = "cross-encoder/ms-marco-MiniLM-L-6-v2"):
        
        # Initialize online retriever
        self.online_retriever = EnhancedMedicalRetriever(
            index_path, metadata_path, embedding_model, rerank_model
        )
        
        # Initialize offline retriever
        self.offline_retriever = OfflineMedicalRetriever()
        
        self.initialized = False
    
    def initialize(self):
        """Initialize all components"""
        if not self.initialized:
            logger.info("Initializing Hybrid Medical Retriever...")
            try:
                self.online_retriever.initialize()
                logger.info("Online retriever initialized successfully")
            except Exception as e:
                logger.warning(f"Online retriever initialization failed: {e}")
                logger.info("Falling back to offline mode")
            
            self.initialized = True
            logger.info("Hybrid Medical Retriever initialized successfully!")
    
    def search_comprehensive(self, query: str, max_results: int = 10) -> List[Dict]:
        """Search using both online and offline sources"""
        if not self.initialized:
            self.initialize()
        
        all_results = []
        
        # Try online search first
        try:
            logger.info("Searching online medical sources...")
            online_results = self.online_retriever.search_comprehensive(query, max_results//2)
            all_results.extend(online_results)
            logger.info(f"Found {len(online_results)} online results")
        except Exception as e:
            logger.warning(f"Online search failed: {e}")
            logger.info("Falling back to offline search")
        
        # Always include offline results as backup
        try:
            logger.info("Searching offline medical knowledge...")
            offline_results = self._search_offline(query, max_results//2)
            all_results.extend(offline_results)
            logger.info(f"Found {len(offline_results)} offline results")
        except Exception as e:
            logger.error(f"Offline search failed: {e}")
        
        # Remove duplicates and limit results
        unique_results = self._remove_duplicates(all_results)
        return unique_results[:max_results]
    
    def _search_offline(self, query: str, max_results: int) -> List[Dict]:
        """Search offline medical knowledge"""
        # Extract potential medical conditions from query
        medical_conditions = self._extract_medical_conditions(query)
        
        results = []
        for condition in medical_conditions[:3]:  # Limit to top 3 conditions
            condition_results = self.offline_retriever.search_medical_condition(condition, "general")
            results.extend(condition_results)
            
            if len(results) >= max_results:
                break
        
        # If no specific conditions found, try general search
        if not results:
            results = self.offline_retriever._get_general_medical_advice(query)
        
        return results
    
    def _extract_medical_conditions(self, query: str) -> List[str]:
        """Extract potential medical conditions from query"""
        query_lower = query.lower()
        
        # Common medical terms and conditions
        medical_terms = [
            'ulcer', 'diabetes', 'hypertension', 'migraine', 'asthma',
            'cancer', 'heart disease', 'stroke', 'pneumonia', 'flu',
            'cold', 'fever', 'headache', 'pain', 'inflammation',
            'infection', 'allergy', 'depression', 'anxiety', 'stress'
        ]
        
        found_conditions = []
        for term in medical_terms:
            if term in query_lower:
                found_conditions.append(term)
        
        return found_conditions
    
    def _remove_duplicates(self, results: List[Dict]) -> List[Dict]:
        """Remove duplicate results based on question similarity"""
        seen_questions = set()
        unique_results = []
        
        for result in results:
            question = result.get('question', '').lower()
            if question and question not in seen_questions:
                seen_questions.add(question)
                unique_results.append(result)
        
        return unique_results
    
    def search_specific_condition(self, condition: str, query_type: str = "treatment") -> List[Dict]:
        """Search for specific medical conditions"""
        if not self.initialized:
            self.initialize()
        
        # Try online search first
        try:
            online_results = self.online_retriever.search_specific_condition(condition, query_type)
            if online_results:
                return online_results
        except Exception as e:
            logger.warning(f"Online condition search failed: {e}")
        
        # Fall back to offline search
        return self.offline_retriever.search_medical_condition(condition, query_type)
    
    def get_medical_definition(self, term: str) -> Optional[Dict]:
        """Get medical definition"""
        if not self.initialized:
            self.initialize()
        
        # Try online first
        try:
            online_definition = self.online_retriever.get_medical_definition(term)
            if online_definition and online_definition.get('definition'):
                return online_definition
        except Exception as e:
            logger.warning(f"Online definition search failed: {e}")
        
        # Fall back to offline
        return self.offline_retriever.get_medical_definition(term)
    
    def display_hybrid_results(self, results: List[Dict], max_items: int = 5, max_length: int = 100):
        """Display results with hybrid source indicators"""
        print(f"\n🔍 Hybrid Medical Search Results (top {min(max_items, len(results))}):")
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
            if 'API' in source or 'PubMed' in source or 'Wikipedia' in source:
                source_icon = "🌐"
            elif 'Knowledge Base' in source:
                source_icon = "📚"
            else:
                source_icon = "🏥"
            
            print(f"{i}. {source_icon} {question}")
            print(f"   💡 {answer}")
            print(f"   📊 Source: {source}")
            print(f"   🔗 {url}")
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
                'is_api_result': 'API' in item.get('source', '') or 'PubMed' in item.get('source', ''),
                'is_offline_result': 'Knowledge Base' in item.get('source', '')
            }
            sources.append(source_info)
        return sources

if __name__ == "__main__":
    # Test the hybrid retriever
    retriever = HybridMedicalRetriever(
        index_path="data/faiss.index",
        metadata_path="data/metadata.pkl"
    )
    
    # Test search
    results = retriever.search_comprehensive("stomach ulcer treatment", max_results=8)
    retriever.display_hybrid_results(results)
