import os
from typing import List, Dict, Optional
import faiss
import numpy as np
from sentence_transformers import SentenceTransformer
import json
from pathlib import Path


class RAGPipeline:
    def __init__(
        self,
        model_name: str = "sentence-transformers/all-MiniLM-L6-v2",
        index_path: str = "data/faiss_index",
        documents_path: str = "data/documents.json"
    ):
        self.model = SentenceTransformer(model_name)
        self.index_path = Path(index_path)
        self.documents_path = Path(documents_path)
        self.documents: List[Dict] = []
        self.index: Optional[faiss.Index] = None
        self.dimension = 384
        
        self.index_path.parent.mkdir(parents=True, exist_ok=True)
        
    def load_documents(self, documents: List[Dict]):
        self.documents = documents
        with open(self.documents_path, 'w') as f:
            json.dump(documents, f, indent=2)
    
    def build_index(self):
        if not self.documents:
            raise ValueError("No documents loaded. Call load_documents first.")
        
        texts = [doc['content'] for doc in self.documents]
        embeddings = self.model.encode(texts, convert_to_numpy=True)
        
        self.dimension = embeddings.shape[1]
        self.index = faiss.IndexFlatL2(self.dimension)
        self.index.add(embeddings.astype('float32'))
        
        faiss.write_index(self.index, str(self.index_path / "index.faiss"))
        print(f"✓ Index built with {len(self.documents)} documents")
    
    def load_index(self):
        index_file = self.index_path / "index.faiss"
        if not index_file.exists():
            raise FileNotFoundError(f"Index not found at {index_file}")
        
        self.index = faiss.read_index(str(index_file))
        
        if self.documents_path.exists():
            with open(self.documents_path, 'r') as f:
                self.documents = json.load(f)
        
        print(f"✓ Index loaded with {len(self.documents)} documents")
    
    def search(self, query: str, top_k: int = 3) -> List[Dict]:
        if self.index is None:
            try:
                self.load_index()
            except FileNotFoundError:
                return []
        
        query_embedding = self.model.encode([query], convert_to_numpy=True)
        
        distances, indices = self.index.search(query_embedding.astype('float32'), top_k)
        
        results = []
        for idx, distance in zip(indices[0], distances[0]):
            if idx < len(self.documents):
                doc = self.documents[idx].copy()
                doc['relevance_score'] = float(1 / (1 + distance))
                results.append(doc)
        
        return results
    
    def add_documents(self, new_documents: List[Dict]):
        self.documents.extend(new_documents)
        self.build_index()


def initialize_rag_with_sample_data():
    sample_documents = [
        {
            "id": "doc_001",
            "title": "Rent Calculation Policy",
            "content": "Rent is calculated based on base rent multiplied by location multiplier plus amenity charges. The base rent depends on the area in square feet. Premium locations have a multiplier of 1.2 to 1.5.",
            "category": "rent"
        },
        {
            "id": "doc_002",
            "title": "Electricity Bill Calculation",
            "content": "Electricity bills are calculated by multiplying units consumed by the rate per unit (currently $0.15/kWh), plus a fixed charge of $10, and adding 10% tax on the subtotal.",
            "category": "utilities"
        },
        {
            "id": "doc_003",
            "title": "Water Bill Policy",
            "content": "Water bills are charged at $2 per 1000 liters consumed. There is a fixed monthly charge of $5. No tax is applied to water bills.",
            "category": "utilities"
        },
        {
            "id": "doc_004",
            "title": "Gas Bill Calculation",
            "content": "Gas consumption is billed at $1.5 per cubic meter. A fixed monthly charge of $8 applies. Tax rate is 5% on the total.",
            "category": "utilities"
        },
        {
            "id": "doc_005",
            "title": "Property Tax Guidelines",
            "content": "Property tax is calculated as a percentage of the property value. The standard rate is 1.5% annually. Exemptions may apply for properties under $100,000 in value.",
            "category": "tax"
        },
        {
            "id": "doc_006",
            "title": "Service Charge Distribution",
            "content": "Building maintenance and service charges are distributed equally among all flats in the building. This includes security, cleaning, elevator maintenance, and common area utilities.",
            "category": "maintenance"
        },
        {
            "id": "doc_007",
            "title": "Late Payment Policy",
            "content": "A late payment fee of 2% per month is charged on overdue rent. After 30 days, an additional penalty of 5% of the outstanding amount is applied.",
            "category": "policy"
        },
        {
            "id": "doc_008",
            "title": "Deposit and Refund Rules",
            "content": "Security deposit is typically 2 months of rent. It is refundable within 30 days of lease termination, minus any damage costs or unpaid bills.",
            "category": "policy"
        },
        {
            "id": "doc_009",
            "title": "Maintenance Request Process",
            "content": "Tenants can submit maintenance requests through the portal. Emergency requests (plumbing, electrical) are handled within 24 hours. Non-emergency requests within 7 days.",
            "category": "maintenance"
        },
        {
            "id": "doc_010",
            "title": "Rent Increase Policy",
            "content": "Rent can be increased annually by a maximum of 5% or based on market rates, whichever is lower. Tenants must be notified 60 days before the increase takes effect.",
            "category": "policy"
        }
    ]
    
    rag = RAGPipeline()
    rag.load_documents(sample_documents)
    rag.build_index()
    
    return rag
