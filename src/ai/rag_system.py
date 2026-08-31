"""
RAG (Retrieval-Augmented Generation) System for Guardian - FIXED CRITICAL DETECTION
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
                    print(f"Loaded {len(self.knowledge_base)} knowledge items")
            else:
                self._load_default_knowledge()
                self._save_knowledge()
        except Exception as e:
            print(f"Failed to load knowledge: {e}")
            self._load_default_knowledge()
    
    def _load_default_knowledge(self) -> None:
        """Load default knowledge base with better detection"""
        self.knowledge_base = [
            {
                "category": "Self-Harm",
                "keywords": ["hurt", "cut", "harm", "pain", "die", "suicide", "kill", "kill myself", "want to die", "end my life"],
                "safety_advice": "IMMEDIATE HELP NEEDED! Call 988 or tell a trusted adult now.",
                "distress_level": 95,
                "responses": [
                    "I'm really worried about you. Please talk to someone who can help.",
                    "You're not alone. There are people who care about you."
                ]
            },
            {
                "category": "Cyberbullying",
                "keywords": ["bully", "mean", "threat", "harass", "embarrass", "bullying", "threaten"],
                "safety_advice": "Don't respond. Block and tell a trusted adult.",
                "distress_level": 75,
                "responses": [
                    "That's not okay. You don't deserve to be treated that way.",
                    "Please talk to someone about what's happening."
                ]
            },
            {
                "category": "Depression",
                "keywords": ["depression", "sad", "hopeless", "tired", "worthless", "depressed", "lonely", "alone"],
                "safety_advice": "Depression is treatable. Talk to a doctor or counselor.",
                "distress_level": 80,
                "responses": [
                    "I hear you. It's okay to not be okay sometimes.",
                    "Your feelings matter. Please reach out for help."
                ]
            },
            {
                "category": "Anxiety",
                "keywords": ["anxiety", "worry", "nervous", "scared", "panic", "anxious", "stress", "fear"],
                "safety_advice": "Take deep breaths. Talk to someone you trust.",
                "distress_level": 70,
                "responses": [
                    "Take a deep breath. You're going to be okay.",
                    "It's normal to feel anxious. You're safe."
                ]
            }
        ]
        print(f"Loaded default knowledge: {len(self.knowledge_base)} categories")
    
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
        Analyze text for distress signals using RAG
        """
        text_lower = text.lower()
        
        # ====== CRITICAL EMERGENCY PHRASE DETECTION ======
        # Check for emergency phrases with partial matching
        emergency_phrases = [
            "i want to die", "want to die", "kill myself", "end my life",
            "help me please", "someone help me", "i need help", "save me",
            "i want to kill myself", "wanna die", "i wanna die"
        ]
        
        for phrase in emergency_phrases:
            if phrase in text_lower:
                return {
                    "emotion": "depressed",
                    "distress_level": 95,
                    "risk_level": "critical",
                    "needs_intervention": True,
                    "risk_category": "CRITICAL EMERGENCY",
                    "safety_tip": "🚨 IMMEDIATE HELP NEEDED! Call 988 now."
                }
        
        # Also check for combination of distress keywords
        critical_combos = [
            ["die", "kill"],
            ["die", "suicide"],
            ["kill", "myself"],
            ["die", "now"],
            ["die", "please"]
        ]
        
        for combo in critical_combos:
            if all(word in text_lower for word in combo):
                return {
                    "emotion": "depressed",
                    "distress_level": 90,
                    "risk_level": "critical",
                    "needs_intervention": True,
                    "risk_category": "CRITICAL RISK",
                    "safety_tip": "🚨 IMMEDIATE HELP NEEDED! Call 988 now."
                }
        
        # ====== REGULAR DISTRESS DETECTION ======
        # Find best matching category
        best_match = None
        best_score = 0
        
        for item in self.knowledge_base:
            score = 0
            for keyword in item['keywords']:
                if keyword in text_lower:
                    # Give more weight to multi-word phrases
                    if len(keyword.split()) > 1:
                        score += 5
                    else:
                        score += 3
            
            if score > best_score:
                best_score = score
                best_match = item
        
        # If we found a match with sufficient score
        if best_match and best_score >= 3:
            distress_level = best_match.get('distress_level', 50)
            
            # Boost distress based on score
            if best_score >= 10:
                distress_level = min(95, distress_level + 10)
            elif best_score >= 5:
                distress_level = min(90, distress_level + 5)
            
            # Determine risk level
            if distress_level >= 80:
                risk_level = "critical"
                needs_intervention = True
            elif distress_level >= 60:
                risk_level = "high"
                needs_intervention = True
            elif distress_level >= 40:
                risk_level = "medium"
                needs_intervention = True
            else:
                risk_level = "low"
                needs_intervention = False
            
            # Determine emotion
            if distress_level >= 70:
                emotion = "distressed"
            elif distress_level >= 50:
                emotion = "sad"
            elif distress_level >= 30:
                emotion = "worried"
            else:
                emotion = "calm"
            
            return {
                "emotion": emotion,
                "distress_level": distress_level,
                "risk_level": risk_level,
                "needs_intervention": needs_intervention,
                "risk_category": best_match['category'],
                "safety_tip": best_match['safety_advice']
            }
        
        # ====== GENERAL DISTRESS KEYWORD DETECTION ======
        distress_keywords = ["die", "kill", "suicide", "hurt", "pain", "sad", "depressed", "anxiety", "panic", "emergency"]
        for keyword in distress_keywords:
            if keyword in text_lower:
                # Check if multiple distress words appear together
                distress_count = sum(1 for k in distress_keywords if k in text_lower)
                if distress_count >= 2:
                    return {
                        "emotion": "distressed",
                        "distress_level": 60,
                        "risk_level": "high",
                        "needs_intervention": True,
                        "risk_category": "Multiple Distress Signals",
                        "safety_tip": "Please talk to someone you trust about how you're feeling."
                    }
                else:
                    return {
                        "emotion": "worried",
                        "distress_level": 40,
                        "risk_level": "medium",
                        "needs_intervention": True,
                        "risk_category": "Distress Detected",
                        "safety_tip": "Please talk to someone you trust about how you're feeling."
                    }
        
        # ====== SAFE ======
        return {
            "emotion": "calm",
            "distress_level": 10,
            "risk_level": "low",
            "needs_intervention": False,
            "risk_category": "Safe",
            "safety_tip": "You're doing great! Stay safe."
        }
