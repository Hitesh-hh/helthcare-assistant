# 🏥 Medical AI Assistant - Your Smart Health Companion


**This system is different because it:**
- ✅ Searches **real medical APIs** (PubMed, Wikipedia, MedlinePlus)
- ✅ Has a **comprehensive offline knowledge base** 
- ✅ Shows you **exactly where each answer came from**
- ✅ Combines multiple sources for **complete information**
- ✅ Works even when APIs are down (offline mode)

## How It Actually Works 🔧

When you ask a medical question, here's what happens behind the scenes:

1. **🌐 API Search** - Queries real medical databases (PubMed, Wikipedia, MedlinePlus)
2. **📚 Knowledge Base** - Searches comprehensive offline medical knowledge
3. **🧠 Smart Ranking** - Uses AI to find the most relevant information
4. **🔗 Source Attribution** - Shows you exactly where each piece of info came from
5. **💡 Smart Answer** - Combines everything into a helpful response

It's like having a medical librarian who never sleeps and can instantly search thousands of medical sources!

## What You Need 🛠️

### Prerequisites
- Python 3.8+ (because older versions are basically ancient)
- A Google Gemini API key (free tier available)
- Internet connection (for API searches, but works offline too!)

### Quick Setup
```bash
# Clone this thing
git clone https://github.com/yourusername/medical-ai-assistant.git
cd medical-ai-assistant

# Install everything
pip install -r requirements.txt

# Set up your API key
echo "GEMINI_API_KEY=your_api_key_here" > .env

# Run it!
python medical_ai_app.py
```

## What's Inside? 📁

```
medical_ai_core/
├── ai_engine/                    # The brain of the operation
│   ├── hybrid_medical_retriever.py    # Combines online + offline search
│   ├── medical_api_integration.py     # Real medical APIs
│   ├── offline_medical_retriever.py   # Offline knowledge base
│   ├── smart_retriever.py            # Local dataset search
│   ├── gemini_llm_handler.py         # AI response generation
│   └── prompt_constructor.py         # Smart prompt building
├── data_processing/              # Handles medical data
│   ├── medical_data_processor.py
│   └── xml_converter.py
├── user_interface/              # How you interact with it
│   └── medical_chat_interface.py
└── config/                      # Settings and configuration
    └── settings.py
```

## 📚 About the Dataset

The assistant is powered by the **MedQuAD dataset** — a trusted collection of real-world medical questions and answers sourced from authoritative sites like **NIH**, **MedlinePlus**, and **Genetic and Rare Diseases Information Center (GARD)**.

Before use, the dataset was cleaned and preprocessed into structured dictionaries containing:
- `question` - Medical questions from patients and healthcare providers
- `answer` - Evidence-based medical answers from authoritative sources
- `source` - Original source (NIH, MedlinePlus, GARD, etc.)
- `filename` - Original XML filename from the dataset
- `url` - Direct link to the source information

This ensures that retrieval is grounded in **validated medical information**, not random internet content.

## Real Medical Sources 🌐

This system pulls information from:

- **MedQuAD Dataset** - Trusted medical Q&A from NIH, MedlinePlus, and GARD
- **PubMed** - Official medical literature database
- **Wikipedia Medical** - Comprehensive medical articles
- **MedlinePlus** - NIH's medical information service
- **Offline Knowledge Base** - Curated medical information for 25+ conditions

## Sample Questions You Can Try 🧪

- "How to treat stomach ulcers?"
- "What are the symptoms of diabetes?"
- "How is high blood pressure managed?"
- "What causes migraines?"
- "How to prevent heart disease?"
- "What are the side effects of antibiotics?"

Just ask naturally - no need to be super formal!

## Features That Make It Awesome ✨

- **🌐 Real API Integration** - Searches actual medical databases
- **📚 Offline Knowledge** - Works even without internet
- **🔍 Smart Search** - Finds the most relevant information
- **📊 Source Attribution** - Shows where each answer came from
- **⚡ Fast Responses** - Gets answers quickly
- **🛡️ Reliable Sources** - Only uses trusted medical information
- **💬 Natural Chat** - Talk to it like a person
- **🔄 Hybrid Mode** - Combines online and offline sources


## Adding More Medical Sources 📈

Want to add more medical APIs? Here's how:

1. **Add new API** in `medical_api_integration.py`
2. **Update offline knowledge** in `offline_medical_retriever.py`
3. **Configure settings** in `config/settings.py`



