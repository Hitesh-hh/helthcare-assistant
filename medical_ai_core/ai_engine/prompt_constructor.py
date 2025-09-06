"""
Prompt Constructor - Builds intelligent prompts for medical LLM interactions
"""

from typing import List, Dict, Optional
import logging

logger = logging.getLogger(__name__)

class MedicalPromptConstructor:
    """Constructs well-structured prompts for medical LLM interactions"""
    
    def __init__(self):
        self.default_instruction = self._get_default_instruction()
    
    def _get_default_instruction(self) -> str:
        """Get the default instruction for medical Q&A"""
        return (
            "You are a helpful medical assistant. Using only the provided medical context below, "
            "answer the user's question as accurately and concisely as possible. "
            "If the answer is not found in the context, clearly state: 'I cannot find this information in the provided medical sources.' "
            "Always prioritize accuracy and cite relevant information from the context."
        )
    
    def build_medical_prompt(self, 
                           user_question: str, 
                           medical_contexts: List[Dict], 
                           max_contexts: int = 3,
                           custom_instruction: Optional[str] = None) -> str:
        """
        Build a comprehensive prompt for medical question answering
        
        Args:
            user_question: The user's medical question
            medical_contexts: List of medical Q&A pairs for context
            max_contexts: Maximum number of contexts to include
            custom_instruction: Custom instruction (uses default if None)
            
        Returns:
            str: Formatted prompt ready for LLM
        """
        # Format medical contexts
        context_sections = self._format_medical_contexts(medical_contexts[:max_contexts])
        
        # Build the complete prompt
        prompt_parts = [
            "🏥 MEDICAL CONTEXT:",
            "=" * 50,
            context_sections,
            "",
            "📋 INSTRUCTIONS:",
            custom_instruction or self.default_instruction,
            "",
            "❓ USER QUESTION:",
            user_question,
            "",
            "💡 ANSWER:"
        ]
        
        return "\n".join(prompt_parts)
    
    def _format_medical_contexts(self, contexts: List[Dict]) -> str:
        """Format medical contexts into readable sections"""
        if not contexts:
            return "No medical context provided."
        
        formatted_contexts = []
        for i, context in enumerate(contexts, 1):
            question = context.get('question', 'No question available')
            answer = context.get('answer', 'No answer available')
            
            context_section = f"""
Q{i}: {question}
A{i}: {answer}
Source: {context.get('source', 'Unknown')}
"""
            formatted_contexts.append(context_section.strip())
        
        return "\n\n".join(formatted_contexts)
    
    def build_simple_prompt(self, question: str, contexts: List[Dict]) -> str:
        """Build a simpler prompt format"""
        context_text = ""
        for i, ctx in enumerate(contexts[:3], 1):
            context_text += f"Q{i}: {ctx.get('question', '')}\nA{i}: {ctx.get('answer', '')}\n\n"
        
        return f"""Context:
{context_text.strip()}

Using only the above context, answer the user's question as accurately and concisely as possible. If the answer is not found in the context, reply: 'Not found in context.'

User Question: {question}"""
    
    def build_research_prompt(self, question: str, contexts: List[Dict]) -> str:
        """Build a research-focused prompt for detailed analysis"""
        context_sections = []
        for i, ctx in enumerate(contexts[:3], 1):
            section = f"""
Medical Source {i}:
Question: {ctx.get('question', '')}
Answer: {ctx.get('answer', '')}
Source: {ctx.get('source', 'Unknown')}
URL: {ctx.get('url', 'N/A')}
"""
            context_sections.append(section.strip())
        
        return f"""MEDICAL RESEARCH REQUEST

Available Medical Sources:
{chr(10).join(context_sections)}

Research Question: {question}

Please provide a comprehensive answer based on the medical sources above. Include:
1. Direct answer to the question
2. Key medical facts and details
3. Source attribution
4. Any important caveats or limitations

Answer:"""
    
    def validate_prompt_length(self, prompt: str, max_length: int = 8000) -> bool:
        """Check if prompt is within acceptable length limits"""
        return len(prompt) <= max_length
    
    def get_prompt_stats(self, prompt: str) -> Dict[str, int]:
        """Get statistics about the prompt"""
        return {
            'total_length': len(prompt),
            'word_count': len(prompt.split()),
            'line_count': len(prompt.split('\n')),
            'context_count': prompt.count('Q') if 'Q' in prompt else 0
        }

if __name__ == "__main__":
    # Test the prompt constructor
    constructor = MedicalPromptConstructor()
    
    # Sample medical contexts
    sample_contexts = [
        {
            'question': 'What is diabetes?',
            'answer': 'Diabetes is a chronic condition that affects how your body processes blood sugar.',
            'source': 'Medical Encyclopedia',
            'url': 'https://example.com'
        }
    ]
    
    # Test different prompt types
    question = "How is diabetes treated?"
    
    print("=== DEFAULT PROMPT ===")
    default_prompt = constructor.build_medical_prompt(question, sample_contexts)
    print(default_prompt)
    print(f"\nPrompt stats: {constructor.get_prompt_stats(default_prompt)}")
    
    print("\n=== SIMPLE PROMPT ===")
    simple_prompt = constructor.build_simple_prompt(question, sample_contexts)
    print(simple_prompt)
