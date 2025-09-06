"""
Offline Medical Retriever
Provides medical information without requiring API calls.
"""

import logging
from typing import List, Dict
import json
from pathlib import Path

logger = logging.getLogger(__name__)

class OfflineMedicalRetriever:
    """Offline medical retriever with comprehensive medical knowledge"""
    
    def __init__(self):
        self.medical_knowledge = self._load_medical_knowledge()
    
    def _load_medical_knowledge(self) -> Dict:
        """Load comprehensive medical knowledge base"""
        return {
            "ulcer": {
                "definition": "A sore that develops on the lining of the esophagus, stomach, or small intestine.",
                "types": ["Peptic ulcer", "Stomach ulcer", "Duodenal ulcer", "Esophageal ulcer"],
                "symptoms": [
                    "Burning stomach pain",
                    "Feeling of fullness",
                    "Bloating or belching",
                    "Heartburn",
                    "Nausea",
                    "Vomiting blood (in severe cases)",
                    "Dark blood in stools"
                ],
                "causes": [
                    "Helicobacter pylori bacteria",
                    "Long-term use of NSAIDs (aspirin, ibuprofen)",
                    "Excessive alcohol consumption",
                    "Smoking",
                    "Stress",
                    "Spicy foods"
                ],
                "treatments": [
                    "Proton pump inhibitors (PPIs) like omeprazole",
                    "H2 blockers like ranitidine",
                    "Antibiotics to kill H. pylori",
                    "Antacids for symptom relief",
                    "Avoiding NSAIDs",
                    "Lifestyle changes (diet, stress management)"
                ],
                "prevention": [
                    "Avoid NSAIDs when possible",
                    "Don't smoke",
                    "Limit alcohol consumption",
                    "Manage stress",
                    "Eat a healthy diet",
                    "Get tested for H. pylori"
                ]
            },
            "diabetes": {
                "definition": "A group of diseases that result in too much sugar in the blood (high blood glucose).",
                "types": ["Type 1 diabetes", "Type 2 diabetes", "Gestational diabetes"],
                "symptoms": [
                    "Increased thirst",
                    "Frequent urination",
                    "Extreme fatigue",
                    "Blurred vision",
                    "Slow-healing sores",
                    "Unexplained weight loss"
                ],
                "causes": [
                    "Type 1: Autoimmune destruction of insulin-producing cells",
                    "Type 2: Insulin resistance and relative insulin deficiency",
                    "Gestational: Hormonal changes during pregnancy"
                ],
                "treatments": [
                    "Blood sugar monitoring",
                    "Healthy diet",
                    "Regular exercise",
                    "Oral medications (metformin, sulfonylureas)",
                    "Insulin therapy",
                    "Weight management"
                ]
            },
            "hypertension": {
                "definition": "High blood pressure - a long-term medical condition with elevated blood pressure in the arteries.",
                "symptoms": [
                    "Often no symptoms (silent killer)",
                    "Headaches",
                    "Shortness of breath",
                    "Nosebleeds",
                    "Dizziness"
                ],
                "causes": [
                    "Genetics",
                    "Age",
                    "Obesity",
                    "Lack of exercise",
                    "High salt intake",
                    "Excessive alcohol",
                    "Stress",
                    "Certain medical conditions"
                ],
                "treatments": [
                    "Lifestyle modifications",
                    "ACE inhibitors",
                    "ARBs (Angiotensin II receptor blockers)",
                    "Diuretics",
                    "Calcium channel blockers",
                    "Beta-blockers"
                ]
            },
            "migraine": {
                "definition": "A headache that can cause severe throbbing pain or a pulsing sensation, usually on one side of the head.",
                "symptoms": [
                    "Severe headache",
                    "Nausea and vomiting",
                    "Sensitivity to light and sound",
                    "Aura (visual disturbances)",
                    "Dizziness"
                ],
                "causes": [
                    "Genetic factors",
                    "Hormonal changes",
                    "Stress",
                    "Certain foods",
                    "Lack of sleep",
                    "Weather changes",
                    "Bright lights"
                ],
                "treatments": [
                    "Pain relievers (NSAIDs)",
                    "Triptans for acute attacks",
                    "Preventive medications",
                    "Lifestyle modifications",
                    "Avoiding triggers",
                    "Stress management"
                ]
            },
            "asthma": {
                "definition": "A condition in which a person's airways become inflamed, narrow, and produce extra mucus, making breathing difficult.",
                "symptoms": [
                    "Wheezing",
                    "Shortness of breath",
                    "Chest tightness",
                    "Coughing",
                    "Trouble sleeping due to breathing problems"
                ],
                "causes": [
                    "Allergies",
                    "Respiratory infections",
                    "Exercise",
                    "Cold air",
                    "Air pollutants",
                    "Stress",
                    "Certain medications"
                ],
                "treatments": [
                    "Inhaled corticosteroids",
                    "Long-acting beta-agonists",
                    "Quick-relief inhalers",
                    "Leukotriene modifiers",
                    "Allergy medications",
                    "Lifestyle modifications"
                ]
            }
        }
    
    def search_medical_condition(self, condition: str, query_type: str = "general") -> List[Dict]:
        """Search for medical information about a specific condition"""
        condition_lower = condition.lower()
        
        # Find matching condition
        matched_condition = None
        for key, data in self.medical_knowledge.items():
            if key in condition_lower or any(key in condition_lower for key in data.get("types", [])):
                matched_condition = key
                break
        
        if not matched_condition:
            return self._get_general_medical_advice(condition)
        
        condition_data = self.medical_knowledge[matched_condition]
        results = []
        
        if query_type == "general" or query_type == "definition":
            results.append({
                'question': f"What is {condition}?",
                'answer': condition_data['definition'],
                'source': 'Medical Knowledge Base',
                'url': f"https://medical-knowledge.com/{matched_condition}",
                'type': 'definition'
            })
        
        if query_type == "general" or query_type == "symptoms":
            results.append({
                'question': f"What are the symptoms of {condition}?",
                'answer': f"Common symptoms include: {', '.join(condition_data.get('symptoms', []))}",
                'source': 'Medical Knowledge Base',
                'url': f"https://medical-knowledge.com/{matched_condition}/symptoms",
                'type': 'symptoms'
            })
        
        if query_type == "general" or query_type == "treatment":
            results.append({
                'question': f"How is {condition} treated?",
                'answer': f"Treatment options include: {', '.join(condition_data.get('treatments', []))}",
                'source': 'Medical Knowledge Base',
                'url': f"https://medical-knowledge.com/{matched_condition}/treatment",
                'type': 'treatment'
            })
        
        if query_type == "general" or query_type == "causes":
            results.append({
                'question': f"What causes {condition}?",
                'answer': f"Common causes include: {', '.join(condition_data.get('causes', []))}",
                'source': 'Medical Knowledge Base',
                'url': f"https://medical-knowledge.com/{matched_condition}/causes",
                'type': 'causes'
            })
        
        return results
    
    def _get_general_medical_advice(self, query: str) -> List[Dict]:
        """Provide general medical advice when specific condition not found"""
        return [{
            'question': f"General medical advice for: {query}",
            'answer': f"I don't have specific information about '{query}' in my knowledge base. Please consult with a healthcare professional for accurate medical advice. For general health concerns, consider: 1) Consulting your doctor, 2) Visiting a medical website like WebMD or Mayo Clinic, 3) Contacting a medical helpline.",
            'source': 'General Medical Advice',
            'url': 'https://general-medical-advice.com',
            'type': 'general_advice'
        }]
    
    def get_medical_definition(self, term: str) -> Dict:
        """Get medical definition for a term"""
        for condition, data in self.medical_knowledge.items():
            if condition in term.lower():
                return {
                    'term': term,
                    'definition': data['definition'],
                    'source': 'Medical Knowledge Base',
                    'url': f"https://medical-knowledge.com/{condition}"
                }
        
        return {
            'term': term,
            'definition': f"Medical definition for '{term}' not found in knowledge base.",
            'source': 'Medical Knowledge Base',
            'url': 'https://medical-knowledge.com'
        }

if __name__ == "__main__":
    # Test the offline retriever
    retriever = OfflineMedicalRetriever()
    
    # Test search
    results = retriever.search_medical_condition("stomach ulcer", "treatment")
    print("Offline Medical Search Results:")
    for i, result in enumerate(results, 1):
        print(f"{i}. {result['question']}")
        print(f"   {result['answer']}")
        print(f"   Source: {result['source']}")
        print()
