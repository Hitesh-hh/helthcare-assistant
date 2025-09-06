"""
Vector Embedder - Creates embeddings and builds FAISS index for medical data
"""

import pandas as pd
import numpy as np
from sentence_transformers import SentenceTransformer
import faiss
import pickle
from pathlib import Path
import logging
from typing import Tuple

logger = logging.getLogger(__name__)

class MedicalVectorEmbedder:
    """Handles embedding generation and FAISS index creation for medical data"""
    
    def __init__(self, model_name: str = "all-MiniLM-L6-v2"):
        self.model_name = model_name
        self.model = None
        self.index = None
        self.metadata = None
        
    def load_embedding_model(self):
        """Load the sentence transformer model"""
        logger.info(f"Loading embedding model: {self.model_name}")
        self.model = SentenceTransformer(self.model_name)
        logger.info("Embedding model loaded successfully")
    
    def prepare_text_for_embedding(self, df: pd.DataFrame) -> list:
        """Prepare question-answer pairs for embedding"""
        texts = []
        for _, row in df.iterrows():
            # Combine question and answer with separator
            combined_text = f"{row['question']} [SEP] {row['answer']}"
            texts.append(combined_text)
        return texts
    
    def generate_embeddings(self, texts: list, batch_size: int = 64) -> np.ndarray:
        """Generate embeddings for the given texts"""
        if self.model is None:
            self.load_embedding_model()
            
        logger.info(f"Generating embeddings for {len(texts)} texts...")
        embeddings = self.model.encode(
            texts, 
            show_progress_bar=True, 
            batch_size=batch_size, 
            convert_to_numpy=True, 
            normalize_embeddings=True
        )
        logger.info(f"Generated embeddings with shape: {embeddings.shape}")
        return embeddings
    
    def build_faiss_index(self, embeddings: np.ndarray) -> faiss.Index:
        """Build FAISS index from embeddings"""
        dim = embeddings.shape[1]
        # Use Inner Product for cosine similarity (since embeddings are normalized)
        self.index = faiss.IndexFlatIP(dim)
        self.index.add(embeddings.astype(np.float32))
        logger.info(f"FAISS index built with {self.index.ntotal} vectors")
        return self.index
    
    def save_index_and_metadata(self, index: faiss.Index, metadata: list, 
                              index_path: str, metadata_path: str):
        """Save FAISS index and metadata to disk"""
        # Save FAISS index
        faiss.write_index(index, index_path)
        logger.info(f"FAISS index saved to {index_path}")
        
        # Save metadata
        with open(metadata_path, "wb") as f:
            pickle.dump(metadata, f)
        logger.info(f"Metadata saved to {metadata_path}")
    
    def process_medical_data(self, csv_path: str, index_path: str, metadata_path: str) -> Tuple[faiss.Index, list]:
        """Complete pipeline: load MedQuAD data, generate embeddings, build index"""
        # Load MedQuAD data
        logger.info(f"Loading MedQuAD data from {csv_path}")
        df = pd.read_csv(csv_path)
        
        # Log MedQuAD dataset info
        logger.info(f"MedQuAD dataset loaded: {len(df)} Q&A pairs")
        if 'source' in df.columns:
            logger.info(f"Sources: {df['source'].value_counts().to_dict()}")
        if 'filename' in df.columns:
            logger.info(f"Sample filenames: {df['filename'].head(3).tolist()}")
        
        # Prepare texts
        texts = self.prepare_text_for_embedding(df)
        
        # Generate embeddings
        embeddings = self.generate_embeddings(texts)
        
        # Build index
        index = self.build_faiss_index(embeddings)
        
        # Prepare metadata
        metadata = df.to_dict(orient="records")
        
        # Save everything
        self.save_index_and_metadata(index, metadata, index_path, metadata_path)
        
        return index, metadata

if __name__ == "__main__":
    embedder = MedicalVectorEmbedder()
    
    # Configuration - use relative paths
    CSV_PATH = "data/medical_data.csv"
    INDEX_PATH = "data/faiss.index"
    METADATA_PATH = "data/metadata.pkl"
    
    # Process data
    index, metadata = embedder.process_medical_data(CSV_PATH, INDEX_PATH, METADATA_PATH)
    print("Embedding and indexing complete!")
