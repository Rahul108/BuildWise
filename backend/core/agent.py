import json
import re
from typing import Dict, List, Optional
from transformers import AutoTokenizer, AutoModelForCausalLM
import torch
from core.calculations import AVAILABLE_TOOLS
from core.rag import RAGPipeline


class LLMAgent:
    def __init__(
        self,
        model_name: str = "microsoft/phi-2",
        device: str = "cpu",
        rag_pipeline: Optional[RAGPipeline] = None
    ):
        self.device = device
        self.tokenizer = AutoTokenizer.from_pretrained(
            model_name,
            trust_remote_code=True
        )
        self.model = AutoModelForCausalLM.from_pretrained(
            model_name,
            trust_remote_code=True,
            torch_dtype=torch.float32 if device == "cpu" else torch.float16
        ).to(device)
        self.model.eval()
        self.rag = rag_pipeline
    
    def classify_intent(self, query: str) -> str:
        intents = [
            "calculate_rent",
            "calculate_utility",
            "calculate_tax",
            "calculate_service_charge",
            "get_information",
            "general_query"
        ]
        
        query_lower = query.lower()
        
        if any(word in query_lower for word in ["rent", "rental", "lease"]):
            return "calculate_rent"
        elif any(word in query_lower for word in ["electricity", "water", "gas", "utility", "bill"]):
            return "calculate_utility"
        elif any(word in query_lower for word in ["tax", "property tax"]):
            return "calculate_tax"
        elif any(word in query_lower for word in ["service charge", "maintenance", "common area"]):
            return "calculate_service_charge"
        elif any(word in query_lower for word in ["policy", "rule", "how", "what", "explain"]):
            return "get_information"
        else:
            return "general_query"
    
    def extract_parameters(self, query: str, tool_name: str) -> Dict:
        numbers = re.findall(r'\d+\.?\d*', query)
        params = {}
        
        if tool_name == "calculate_rent":
            if len(numbers) >= 2:
                params = {
                    "base_rent": float(numbers[0]),
                    "area_sqft": float(numbers[1])
                }
                if len(numbers) >= 3:
                    params["location_multiplier"] = float(numbers[2])
        
        elif tool_name == "calculate_utility_bill":
            if len(numbers) >= 2:
                params = {
                    "units_consumed": float(numbers[0]),
                    "rate_per_unit": float(numbers[1])
                }
        
        elif tool_name == "calculate_property_tax":
            if len(numbers) >= 2:
                params = {
                    "property_value": float(numbers[0]),
                    "tax_rate": float(numbers[1])
                }
        
        elif tool_name == "calculate_service_charge":
            if len(numbers) >= 2:
                params = {
                    "base_charge": float(numbers[0]),
                    "flat_count": int(numbers[1])
                }
        
        return params
    
    def call_tool(self, tool_name: str, parameters: Dict) -> Dict:
        if tool_name not in AVAILABLE_TOOLS:
            return {"error": f"Tool {tool_name} not found"}
        
        tool_info = AVAILABLE_TOOLS[tool_name]
        func = tool_info["function"]
        
        try:
            result = func(**parameters)
            return {"success": True, "result": result}
        except Exception as e:
            return {"success": False, "error": str(e)}
    
    def generate_response(self, query: str, context: Optional[str] = None) -> str:
        prompt = f"""You are a helpful assistant for a building management system.

Context: {context if context else 'No additional context'}

Question: {query}

Answer: Provide a clear and concise answer based on the context."""

        inputs = self.tokenizer(prompt, return_tensors="pt").to(self.device)
        
        with torch.no_grad():
            outputs = self.model.generate(
                inputs.input_ids,
                max_length=inputs.input_ids.shape[1] + 150,
                temperature=0.7,
                do_sample=True,
                top_p=0.9,
                pad_token_id=self.tokenizer.eos_token_id
            )
        
        response = self.tokenizer.decode(outputs[0], skip_special_tokens=True)
        
        answer = response.split("Answer:")[-1].strip()
        
        return answer[:500]
    
    def process_query(self, query: str) -> Dict:
        intent = self.classify_intent(query)
        
        result = {
            "query": query,
            "intent": intent,
            "answer": "",
            "tool_called": None,
            "tool_result": None,
            "sources": []
        }
        
        if intent == "get_information" or intent == "general_query":
            if self.rag:
                retrieved_docs = self.rag.search(query, top_k=3)
                context = "\n\n".join([doc['content'] for doc in retrieved_docs])
                result["sources"] = [doc['title'] for doc in retrieved_docs]
                
                result["answer"] = self.generate_response(query, context)
            else:
                result["answer"] = "RAG pipeline not initialized. Cannot retrieve information."
        
        else:
            tool_mapping = {
                "calculate_rent": "calculate_rent",
                "calculate_utility": "calculate_utility_bill",
                "calculate_tax": "calculate_property_tax",
                "calculate_service_charge": "calculate_service_charge"
            }
            
            tool_name = tool_mapping.get(intent)
            
            if tool_name:
                params = self.extract_parameters(query, tool_name)
                
                if params:
                    tool_result = self.call_tool(tool_name, params)
                    result["tool_called"] = tool_name
                    result["tool_result"] = tool_result
                    
                    if tool_result.get("success"):
                        result["answer"] = f"Calculation complete. Result: {json.dumps(tool_result['result'], indent=2)}"
                    else:
                        result["answer"] = f"Error: {tool_result.get('error')}"
                else:
                    result["answer"] = "Could not extract required parameters from your query. Please provide numerical values."
            else:
                result["answer"] = "I understand your intent but cannot process this request yet."
        
        return result


class SimpleLLMAgent:
    def __init__(self, rag_pipeline: Optional[RAGPipeline] = None):
        self.rag = rag_pipeline
    
    def classify_intent(self, query: str) -> str:
        query_lower = query.lower()
        
        if any(word in query_lower for word in ["rent", "rental", "lease"]):
            return "calculate_rent"
        elif any(word in query_lower for word in ["electricity", "water", "gas", "utility", "bill"]):
            return "calculate_utility"
        elif any(word in query_lower for word in ["tax", "property tax"]):
            return "calculate_tax"
        elif any(word in query_lower for word in ["service charge", "maintenance", "common area"]):
            return "calculate_service_charge"
        elif any(word in query_lower for word in ["policy", "rule", "how", "what", "explain"]):
            return "get_information"
        else:
            return "general_query"
    
    def extract_parameters(self, query: str, tool_name: str) -> Dict:
        numbers = re.findall(r'\d+\.?\d*', query)
        params = {}
        
        if tool_name == "calculate_rent":
            if len(numbers) >= 2:
                params = {
                    "base_rent": float(numbers[0]),
                    "area_sqft": float(numbers[1])
                }
                if len(numbers) >= 3:
                    params["location_multiplier"] = float(numbers[2])
        
        elif tool_name == "calculate_utility_bill":
            if len(numbers) >= 2:
                params = {
                    "units_consumed": float(numbers[0]),
                    "rate_per_unit": float(numbers[1])
                }
        
        elif tool_name == "calculate_property_tax":
            if len(numbers) >= 2:
                params = {
                    "property_value": float(numbers[0]),
                    "tax_rate": float(numbers[1])
                }
        
        elif tool_name == "calculate_service_charge":
            if len(numbers) >= 2:
                params = {
                    "base_charge": float(numbers[0]),
                    "flat_count": int(numbers[1])
                }
        
        return params
    
    def call_tool(self, tool_name: str, parameters: Dict) -> Dict:
        if tool_name not in AVAILABLE_TOOLS:
            return {"error": f"Tool {tool_name} not found"}
        
        tool_info = AVAILABLE_TOOLS[tool_name]
        func = tool_info["function"]
        
        try:
            result = func(**parameters)
            return {"success": True, "result": result}
        except Exception as e:
            return {"success": False, "error": str(e)}
    
    def process_query(self, query: str) -> Dict:
        intent = self.classify_intent(query)
        
        result = {
            "query": query,
            "intent": intent,
            "answer": "",
            "tool_called": None,
            "tool_result": None,
            "sources": []
        }
        
        if intent == "get_information" or intent == "general_query":
            if self.rag:
                retrieved_docs = self.rag.search(query, top_k=3)
                context = "\n\n".join([f"{doc['title']}: {doc['content']}" for doc in retrieved_docs])
                result["sources"] = [doc['title'] for doc in retrieved_docs]
                result["answer"] = context
            else:
                result["answer"] = "RAG pipeline not initialized."
        else:
            tool_mapping = {
                "calculate_rent": "calculate_rent",
                "calculate_utility": "calculate_utility_bill",
                "calculate_tax": "calculate_property_tax",
                "calculate_service_charge": "calculate_service_charge"
            }
            
            tool_name = tool_mapping.get(intent)
            
            if tool_name:
                params = self.extract_parameters(query, tool_name)
                
                if params:
                    tool_result = self.call_tool(tool_name, params)
                    result["tool_called"] = tool_name
                    result["tool_result"] = tool_result
                    
                    if tool_result.get("success"):
                        result["answer"] = f"Calculation complete. Result: {json.dumps(tool_result['result'], indent=2)}"
                    else:
                        result["answer"] = f"Error: {tool_result.get('error')}"
                else:
                    result["answer"] = "Could not extract required parameters. Please provide numerical values."
            else:
                result["answer"] = "Cannot process this request."
        
        return result
