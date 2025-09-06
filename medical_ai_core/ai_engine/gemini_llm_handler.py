"""
Gemini LLM Handler - Manages Google Gemini API interactions for medical Q&A
"""

import os
import logging
from typing import Generator, Optional
from dotenv import load_dotenv
import google.generativeai as genai

logger = logging.getLogger(__name__)

class GeminiLLMHandler:
    """Handles Google Gemini API calls for medical question answering"""
    
    def __init__(self, model_name: str = "gemini-1.5-pro"):
        self.model_name = model_name
        self.model = None
        self._setup_api()
    
    def _setup_api(self):
        """Setup Gemini API with authentication"""
        load_dotenv()
        api_key = os.getenv("GEMINI_API_KEY")
        
        if not api_key:
            raise EnvironmentError(
                "GEMINI_API_KEY environment variable not set. "
                "Please set your Gemini API key in the .env file."
            )
        
        genai.configure(api_key=api_key)
        self.model = genai.GenerativeModel(self.model_name)
        logger.info(f"Gemini API configured with model: {self.model_name}")
    
    def generate_response(self, prompt: str, stream: bool = True) -> Generator[str, None, None]:
        """
        Generate response using Gemini LLM
        
        Args:
            prompt: The input prompt for the LLM
            stream: Whether to stream the response
            
        Yields:
            str: Text chunks as they arrive (if streaming)
        """
        try:
            if stream:
                response = self.model.generate_content(prompt, stream=True)
                for chunk in response:
                    if chunk.text:
                        yield chunk.text
            else:
                response = self.model.generate_content(prompt)
                yield response.text
                
        except Exception as e:
            logger.error(f"Error generating response: {e}")
            yield f"Sorry, I encountered an error: {str(e)}"
    
    def get_full_response(self, prompt: str) -> str:
        """Get complete response without streaming"""
        response_generator = self.generate_response(prompt, stream=False)
        return ''.join(response_generator)
    
    def truncate_response(self, response_generator: Generator[str, None, None], 
                         max_words: int = 40) -> str:
        """
        Truncate streaming response to specified word count
        
        Args:
            response_generator: Generator yielding text chunks
            max_words: Maximum number of words to return
            
        Returns:
            str: Truncated response
        """
        words = []
        for chunk in response_generator:
            for word in chunk.split():
                words.append(word)
                if len(words) >= max_words:
                    return ' '.join(words) + '...'
        return ' '.join(words)
    
    def is_healthy(self) -> bool:
        """Check if the API is working properly"""
        try:
            test_prompt = "Hello, are you working?"
            response = self.get_full_response(test_prompt)
            return len(response) > 0
        except Exception as e:
            logger.error(f"Health check failed: {e}")
            return False

if __name__ == "__main__":
    # Test the Gemini handler
    handler = GeminiLLMHandler()
    
    if handler.is_healthy():
        print("✅ Gemini API is working!")
        
        test_prompt = "What is the capital of France?"
        print("\nTesting response generation:")
        for chunk in handler.generate_response(test_prompt):
            print(chunk, end="")
    else:
        print("❌ Gemini API is not working. Check your API key.")
