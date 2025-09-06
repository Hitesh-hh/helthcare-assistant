"""
Medical Data Processor - Handles loading and processing of MedQuAD medical Q&A data
"""

import pandas as pd
from typing import List, Dict, Optional
from pathlib import Path
import logging
from .medquad_processor import MedQuADProcessor

logger = logging.getLogger(__name__)

class MedicalDataProcessor:
    """Handles MedQuAD medical data loading and preprocessing"""
    
    def __init__(self, csv_path: str = "data/medquad_processed.csv"):
        self.csv_path = csv_path
        self.medquad_processor = MedQuADProcessor()
        self.data: Optional[List[Dict]] = None
        
    def load_medical_data(self) -> List[Dict]:
        """
        Loads MedQuAD medical Q&A data from CSV and returns structured dictionaries
        Each dict contains: question, answer, source, filename, url
        """
        try:
            # Ensure MedQuAD data is processed
            if not Path(self.csv_path).exists():
                logger.info("MedQuAD data not found, processing...")
                self.medquad_processor.process_all_medquad_data()
            
            if not Path(self.csv_path).exists():
                raise FileNotFoundError(f"MedQuAD data file not found: {self.csv_path}")
                
            df = pd.read_csv(self.csv_path)
            
            # Ensure all required fields are present
            required_fields = ['question', 'answer', 'source', 'filename', 'url']
            missing_fields = [field for field in required_fields if field not in df.columns]
            
            if missing_fields:
                logger.warning(f"Missing fields in MedQuAD data: {missing_fields}")
                # Add missing fields with default values
                for field in missing_fields:
                    if field == 'filename':
                        df[field] = 'medquad_' + df.index.astype(str) + '.xml'
                    else:
                        df[field] = 'Unknown'
            
            self.data = df.to_dict(orient="records")
            logger.info(f"Successfully loaded {len(self.data)} MedQuAD Q&A pairs")
            logger.info(f"Sources: {df['source'].value_counts().to_dict()}")
            return self.data
            
        except Exception as e:
            logger.error(f"Error loading MedQuAD data: {e}")
            raise
    
    def get_sample_data(self, n: int = 5) -> List[Dict]:
        """Get a sample of the loaded data"""
        if self.data is None:
            self.load_medical_data()
        return self.data[:n] if self.data else []
    
    def search_by_keyword(self, keyword: str) -> List[Dict]:
        """Search for Q&A pairs containing a specific keyword"""
        if self.data is None:
            self.load_medical_data()
            
        results = []
        keyword_lower = keyword.lower()
        
        for item in self.data:
            if (keyword_lower in item.get('question', '').lower() or 
                keyword_lower in item.get('answer', '').lower()):
                results.append(item)
                
        return results

if __name__ == "__main__":
    processor = MedicalDataProcessor("data/medical_data.csv")
    data = processor.load_medical_data()
    print(f"Loaded {len(data)} medical Q&A pairs")
    if data:
        print("Sample:", data[0])
