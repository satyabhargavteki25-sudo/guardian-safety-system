"""
RAG (Retrieval-Augmented Generation) System for Safety Monitoring
"""

import json
from typing import Dict, List, Optional
from pathlib import Path


class RAGSystem:
    """RAG System for knowledge retrieval and analysis"""
    
    def __init__(self, knowledge_path: Optional[str] = None):
        self.knowledge_base = []
        self.knowledge_path = knowledge_path or "data/knowledge_base.json"
        self.load_knowledge()
    
    def load_knowledge(self) -> None:
        """Load knowledge base from file or default"""
        try:
            if Path(self.knowledge_path).exists():
                with open(self.knowledge_path, 'r') as f:
                    self.knowledge_base = json.load(f)
            else:
                self._load_default_knowledge()
                self._save_knowledge()
        except Exception as e:
            print(f"?? Failed to load knowledge: {e}")
            self._load_default_knowledge()
    
    def _load_default_knowledge(self) -> None:
        """Load default safety monitoring knowledge base"""
        self.knowledge_base = [
            {
                "category": "Assistance-Required",
                "keywords": ["hurt", "pain", "emergency", "help", "save"],
                "safety_advice": "?? IMMEDIATE HELP NEEDED! Please reach out to emergency resources or a trusted contact.",
                "responses": [
                    "I am concerned about your safety. Please connect with someone who can assist you.",
                    "You don't have to face this alone. Help is available."
                ]
            },
            {
                "category": "Online-Safety",
                "keywords": ["bully", "mean", "threat", "harass", "embarrass"],
                "safety_advice": "?? Secure your account, restrict interactions, and inform someone you trust.",
                "responses": [
                    "No one deserves to be treated that way.",
                    "Consider documenting this behavior and seeking assistance from a supportive platform or contact."
                ]
            },
            {
                "category": "Emotional-Support",
                "keywords": ["sad", "hopeless", "tired", "alone"],
                "safety_advice": "?? Talking to a counselor, doctor, or trusted peer can make a difference.",
                "responses": [
                    "I understand this is difficult. It is completely okay to seek a listening ear.",
                    "Your well-being is important. Please consider reaching out for support."
                ]
            },
            {
                "category": "Stress-Management",
                "keywords": ["anxiety", "worry", "nervous", "scared", "panic"],
                "safety_advice": "?? Consider pausing for deep breaths. Speaking to a professional or loved one can help lower stress.",
                "responses": [
                    "Take things one moment at a time. You are in a safe place.",
                    "It is perfectly natural to feel overwhelmed. Support is always accessible."
                ]
            }
        ]
    
    def _save_knowledge(self) -> None:
        """Save knowledge base to file"""
        try:
            Path("data").mkdir(exist_ok=True)
            with open(self.knowledge_path, 'w') as f:
                json.dump(self.knowledge_base, f, indent=2)
        except:
            pass
    
    def analyze_text(self, text: str) -> Dict:
        """
        Analyze text for safety or distress signals using RAG
        """
        text_lower = text.lower()
        
        # Check explicit intervention phrases
        emergency_phrases = [
            "help me please", "someone help me", "i need help", "emergency"
        ]
        
        for phrase in emergency_phrases:
            if phrase in text_lower:
                return {
                    "emotion": "distressed",
                    "distress_level": 95,
                    "risk_level": "critical",
                    "needs_intervention": True,
                    "risk_category": "Critical Risk",
                    "safety_tip": "?? IMMEDIATE HELP NEEDED! Please contact local emergency services immediately."
                }
        
        # Find best matching category
        best_match = None
        best_score = 0
        
        for item in self.knowledge_base:
            score = sum(2 for keyword in item['keywords'] if keyword in text_lower)
            if score > best_score:
                best_score = score
                best_match = item
        
        if best_match and best_score > 0:
            distress_map = {
                "Assistance-Required": 90,
                "Online-Safety": 75,
                "Emotional-Support": 80,
                "Stress-Management": 70
            }
            distress = distress_map.get(best_match['category'], 50)
            
            return {
                "emotion": "sad" if distress > 70 else "anxious",
                "distress_level": distress,
                "risk_level": "critical" if distress > 80 else "high" if distress > 60 else "medium",
                "needs_intervention": distress > 60,
                "risk_category": best_match['category'],
                "safety_tip": best_match['safety_advice']
            }
        
        # Default: safe analysis
        return {
            "emotion": "calm",
            "distress_level": 10,
            "risk_level": "low",
            "needs_intervention": False,
            "risk_category": "Safe",
            "safety_tip": "Everything appears stable. Stay safe!"
        }
    
    def add_knowledge(self, category: str, keywords: List[str], 
                     safety_advice: str, responses: List[str]) -> None:
        """Add new knowledge to base"""
        self.knowledge_base.append({
            "category": category,
            "keywords": keywords,
            "safety_advice": safety_advice,
            "responses": responses
        })
        self._save_knowledge()
