"""
XML to CSV Converter - Converts medical XML data to structured CSV format
"""

import xml.etree.ElementTree as ET
import pandas as pd
from typing import List, Dict, Optional
import os
import glob
import logging

logger = logging.getLogger(__name__)

class MedicalXMLConverter:
    """Converts medical XML files to structured CSV format"""
    
    def __init__(self, base_dir: str = "../MedQuAD/raw_data"):
        self.base_dir = base_dir
        
    def parse_medical_xml(self, xml_path: str) -> List[Dict]:
        """Parse a single medical XML file and extract Q&A pairs"""
        try:
            tree = ET.parse(xml_path)
            root = tree.getroot()
            
            doc_id = root.attrib.get('id', 'unknown')
            source = root.attrib.get('source', 'unknown')
            url = root.attrib.get('url', '')
            
            # Extract medical focus and UMLS data
            focus = root.findtext('Focus', '')
            umls_data = self._extract_umls_data(root)
            
            # Extract Q&A pairs
            qa_pairs = []
            for qapair in root.findall('.//QAPair'):
                qa_data = self._extract_qa_pair(qapair, doc_id, source, url, focus, umls_data)
                if qa_data:
                    qa_pairs.append(qa_data)
                    
            return qa_pairs
            
        except Exception as e:
            logger.error(f"Error parsing {xml_path}: {e}")
            return []
    
    def _extract_umls_data(self, root) -> Dict:
        """Extract UMLS medical coding data"""
        umls_data = {
            'umls_cui': None,
            'umls_semantic_type': None,
            'umls_semantic_group': None
        }
        
        umls = root.find('.//UMLS')
        if umls is not None:
            cui_elem = umls.find('.//CUI')
            if cui_elem is not None:
                umls_data['umls_cui'] = cui_elem.text
                
            sem_type_elem = umls.find('.//SemanticType')
            if sem_type_elem is not None:
                umls_data['umls_semantic_type'] = sem_type_elem.text
                
            sem_group_elem = umls.find('.//SemanticGroup')
            if sem_group_elem is not None:
                umls_data['umls_semantic_group'] = sem_group_elem.text
                
        return umls_data
    
    def _extract_qa_pair(self, qapair, doc_id, source, url, focus, umls_data) -> Optional[Dict]:
        """Extract individual Q&A pair data"""
        question_elem = qapair.find('Question')
        answer_elem = qapair.find('Answer')
        
        if question_elem is None or answer_elem is None:
            return None
            
        question = question_elem.text.strip() if question_elem.text else ''
        answer = answer_elem.text.strip() if answer_elem.text else ''
        
        if not question or not answer:
            return None
            
        return {
            'document_id': doc_id,
            'source': source,
            'url': url,
            'focus': focus,
            'umls_cui': umls_data['umls_cui'],
            'umls_semantic_type': umls_data['umls_semantic_type'],
            'umls_semantic_group': umls_data['umls_semantic_group'],
            'qapair_pid': qapair.attrib.get('pid'),
            'question_qid': question_elem.attrib.get('qid'),
            'question_qtype': question_elem.attrib.get('qtype'),
            'question': question,
            'answer': answer
        }
    
    def convert_all_xml_files(self, output_path: str = "data/medical_data.csv") -> int:
        """Convert all XML files in the directory to CSV"""
        xml_files = glob.glob(os.path.join(self.base_dir, '**', '*.xml'), recursive=True)
        logger.info(f"Found {len(xml_files)} XML files to process")
        
        all_qa_pairs = []
        errors = []
        
        for xml_path in xml_files:
            try:
                qa_pairs = self.parse_medical_xml(xml_path)
                all_qa_pairs.extend(qa_pairs)
                logger.info(f"Processed {xml_path}: {len(qa_pairs)} Q&A pairs")
            except Exception as e:
                error_msg = f"Error processing {xml_path}: {e}"
                logger.error(error_msg)
                errors.append((xml_path, str(e)))
        
        # Save to CSV
        df = pd.DataFrame(all_qa_pairs)
        df.to_csv(output_path, index=False)
        logger.info(f"Converted {len(df)} Q&A pairs to {output_path}")
        
        if errors:
            logger.warning(f"Encountered errors in {len(errors)} files")
            for xml_path, err in errors:
                logger.warning(f"{xml_path}: {err}")
        
        return len(all_qa_pairs)

if __name__ == "__main__":
    converter = MedicalXMLConverter()
    total_pairs = converter.convert_all_xml_files()
    print(f"Conversion complete! Processed {total_pairs} Q&A pairs")
