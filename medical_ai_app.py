"""
Medical AI App - Your Personal Health Assistant
A smart medical question-answering system that actually knows what it's talking about!

This is the main entry point for the Medical AI Core system.
"""

import sys
import logging
from pathlib import Path

# Add the project root to Python path
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

from medical_ai_core.user_interface.medical_chat_interface import MedicalChatInterface
from medical_ai_core.config.settings import DEMO_QUERIES

def setup_logging():
    """Setup logging configuration"""
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        handlers=[
            logging.StreamHandler(),
            logging.FileHandler('medical_ai.log')
        ]
    )

def print_welcome():
    """Print welcome message and instructions"""
    print("🏥" + "=" * 58 + "🏥")
    print("    WELCOME TO MEDICAL AI ASSISTANT v2.0")
    print("    Your Personal Health Information Hub")
    print("🏥" + "=" * 58 + "🏥")
    print()
    print("This AI assistant can help answer medical questions using")
    print("trusted medical sources from NIH, MedlinePlus, and GARD.")
    print()
    print("💡 What you can do:")
    print("   • Ask about medical conditions and treatments")
    print("   • Get information about symptoms and causes")
    print("   • Learn about inherited diseases and genetics")
    print("   • Access reliable medical information sources")
    print()

def get_user_choice():
    """Get user's choice for how to run the app"""
    print("🚀 How would you like to start?")
    print("   1. Interactive Chat Mode (ask your own questions)")
    print("   2. Demo Mode (see sample questions)")
    print("   3. Quick Test (try a sample question)")
    print("   4. Exit")
    print()
    
    while True:
        try:
            choice = input("Enter your choice (1-4): ").strip()
            if choice in ['1', '2', '3', '4']:
                return choice
            else:
                print("Please enter 1, 2, 3, or 4")
        except KeyboardInterrupt:
            print("\n👋 Goodbye!")
            sys.exit(0)

def run_quick_test(interface):
    """Run a quick test with a sample question"""
    print("\n🧪 Quick Test Mode")
    print("-" * 30)
    
    test_question = DEMO_QUERIES[0]
    print(f"Testing with: {test_question}")
    print()
    
    try:
        response = interface.ask_medical_question(test_question, max_results=5)
        if 'error' not in response:
            print("\n✅ Quick test completed successfully!")
        else:
            print(f"\n❌ Quick test failed: {response['error']}")
    except Exception as e:
        print(f"\n❌ Quick test error: {e}")

def main():
    """Main application entry point"""
    setup_logging()
    logger = logging.getLogger(__name__)
    
    try:
        print_welcome()
        
        # Initialize the medical AI interface
        logger.info("Initializing Medical AI Assistant...")
        interface = MedicalChatInterface(
            index_path="data/faiss.index",
            metadata_path="data/metadata.pkl"
        )
        logger.info("Medical AI Assistant initialized successfully!")
        
        while True:
            choice = get_user_choice()
            
            if choice == '1':
                # Interactive mode
                interface.run_interactive_session()
                break
                
            elif choice == '2':
                # Demo mode
                interface.run_demo_mode()
                break
                
            elif choice == '3':
                # Quick test
                run_quick_test(interface)
                break
                
            elif choice == '4':
                # Exit
                print("👋 Thanks for using Medical AI Assistant!")
                break
        
    except KeyboardInterrupt:
        print("\n\n👋 Goodbye! Take care of your health!")
        sys.exit(0)
    except Exception as e:
        logger.error(f"Application error: {e}")
        print(f"\n❌ Application error: {e}")
        print("Please check the logs for more details.")
        sys.exit(1)

if __name__ == "__main__":
    main()
