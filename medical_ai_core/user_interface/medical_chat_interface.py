"""
Medical Chat Interface - User-friendly interface for medical Q&A system
"""

import logging
from typing import List, Dict, Optional
from ..ai_engine.hybrid_medical_retriever import HybridMedicalRetriever
from ..ai_engine.gemini_llm_handler import GeminiLLMHandler
from ..ai_engine.prompt_constructor import MedicalPromptConstructor
from ..config.settings import DEMO_QUERIES, MAX_CONTEXTS, MAX_WORDS_PREVIEW

logger = logging.getLogger(__name__)

class MedicalChatInterface:
    """Main interface for the medical Q&A system"""
    
    def __init__(self, 
                 index_path: str,
                 metadata_path: str,
                 gemini_model: str = "gemini-1.5-pro"):
        self.retriever = HybridMedicalRetriever(index_path, metadata_path)
        self.llm_handler = GeminiLLMHandler(gemini_model)
        self.prompt_constructor = MedicalPromptConstructor()
        
        # Initialize components
        self._initialize_system()
    
    def _initialize_system(self):
        """Initialize all system components"""
        try:
            logger.info("Initializing Medical Chat Interface...")
            self.retriever.initialize()
            logger.info("✅ System initialized successfully!")
        except Exception as e:
            logger.error(f"❌ Failed to initialize system: {e}")
            raise
    
    def ask_medical_question(self, question: str, 
                           max_results: int = 10,
                           show_sources: bool = True,
                           stream_response: bool = True) -> Dict:
        """
        Ask a medical question and get a comprehensive response
        
        Args:
            question: The medical question to ask
            max_results: Maximum number of results to retrieve
            show_sources: Whether to include source attribution
            stream_response: Whether to stream the LLM response
            
        Returns:
            Dict containing answer, sources, and metadata
        """
        try:
            logger.info(f"Processing medical question: {question[:50]}...")
            
            # Step 1: Retrieve relevant medical documents using enhanced search
            retrieved_docs = self.retriever.search_comprehensive(question, max_results=max_results)
            
            # Step 2: Display retrieved documents
            self.retriever.display_hybrid_results(retrieved_docs, max_items=3)
            
            # Step 3: Build prompt with medical context
            prompt = self.prompt_constructor.build_medical_prompt(
                question, retrieved_docs, max_contexts=MAX_CONTEXTS
            )
            
            # Step 4: Generate response
            print("\n🤖 AI Medical Assistant Response:")
            print("=" * 50)
            
            if stream_response:
                response_generator = self.llm_handler.generate_response(prompt, stream=True)
                full_response = ""
                for chunk in response_generator:
                    print(chunk, end="", flush=True)
                    full_response += chunk
                print()  # New line after streaming
            else:
                full_response = self.llm_handler.get_full_response(prompt)
                print(full_response)
            
            # Step 5: Prepare response data
            response_data = {
                'question': question,
                'answer': full_response,
                'sources': self.retriever.get_source_attribution(retrieved_docs) if show_sources else [],
                'retrieved_count': len(retrieved_docs),
                'context_used': len(retrieved_docs[:MAX_CONTEXTS])
            }
            
            # Step 6: Display sources if requested
            if show_sources and response_data['sources']:
                self._display_enhanced_sources(response_data['sources'])
            
            return response_data
            
        except Exception as e:
            logger.error(f"Error processing question: {e}")
            return {
                'question': question,
                'answer': f"Sorry, I encountered an error: {str(e)}",
                'sources': [],
                'error': str(e)
            }
    
    def _display_enhanced_sources(self, sources: List[Dict]):
        """Display enhanced source attribution information"""
        print(f"\n📚 Enhanced Medical Sources ({len(sources)}):")
        print("-" * 50)
        
        for source in sources:
            source_icon = "🌐" if source.get('is_api_result', False) else "📚"
            print(f"{source['rank']}. {source_icon} {source['title']}")
            print(f"   🔗 {source['url']}")
            print(f"   📊 Source: {source['source']}")
            print(f"   📈 Score: {source['rerank_score']:.3f}")
            print()
    
    def _display_sources(self, sources: List[Dict]):
        """Display source attribution information (legacy method)"""
        self._display_enhanced_sources(sources)
    
    def run_interactive_session(self):
        """Run an interactive chat session"""
        print("🏥 Welcome to Medical AI Assistant!")
        print("Ask me any medical question, or type 'quit' to exit.")
        print("=" * 60)
        
        # Show demo queries
        print("\n💡 Sample questions you can try:")
        for i, query in enumerate(DEMO_QUERIES[:3], 1):
            print(f"   {i}. {query}")
        
        print("\n" + "=" * 60)
        
        while True:
            try:
                # Get user input
                user_input = input("\n❓ Your medical question: ").strip()
                
                if not user_input:
                    print("Please enter a question or type 'quit' to exit.")
                    continue
                
                if user_input.lower() in ['quit', 'exit', 'bye']:
                    print("👋 Goodbye! Take care of your health!")
                    break
                
                # Process the question
                response = self.ask_medical_question(user_input)
                
                # Check for errors
                if 'error' in response:
                    print(f"❌ Error: {response['error']}")
                    continue
                
                print(f"\n✅ Processed successfully! Used {response['context_used']} medical sources.")
                
            except KeyboardInterrupt:
                print("\n\n👋 Goodbye! Take care of your health!")
                break
            except Exception as e:
                logger.error(f"Unexpected error in interactive session: {e}")
                print(f"❌ An unexpected error occurred: {e}")
    
    def run_demo_mode(self):
        """Run demo mode with predefined questions"""
        print("🎯 Running Medical AI Assistant Demo")
        print("=" * 50)
        
        for i, question in enumerate(DEMO_QUERIES, 1):
            print(f"\n🔍 Demo Question {i}: {question}")
            print("-" * 50)
            
            response = self.ask_medical_question(question, max_results=5)
            
            if 'error' not in response:
                print(f"✅ Demo {i} completed successfully!")
            else:
                print(f"❌ Demo {i} failed: {response['error']}")
            
            if i < len(DEMO_QUERIES):
                input("\nPress Enter to continue to next demo...")
        
        print("\n🎉 Demo completed! Thanks for trying the Medical AI Assistant.")

if __name__ == "__main__":
    # Configure logging
    logging.basicConfig(level=logging.INFO)
    
    # Initialize the interface
    interface = MedicalChatInterface(
        index_path="../MedQuAD/data/faiss.index",
        metadata_path="../MedQuAD/data/metadata.pkl"
    )
    
    # Run interactive session
    interface.run_interactive_session()
