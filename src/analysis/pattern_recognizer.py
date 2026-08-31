"""
Pattern recognizer for detecting monitoring metrics
"""

from collections import deque
from typing import Dict, List


class PatternRecognizer:
    """Recognizes patterns in text and monitoring metrics over time"""
    
    def __init__(self, history_size: int = 20):
        self.text_history = deque(maxlen=history_size)
        self.distress_history = deque(maxlen=history_size)
    
    def analyze(self, text: str, emotion: str, distress: int) -> Dict:
        """Analyze patterns in the historical stream data"""
        self.text_history.append(text)
        self.distress_history.append(distress)
        
        patterns = []
        
        # Check for escalation pattern
        if len(self.distress_history) >= 3:
            recent = list(self.distress_history)[-3:]
            if all(recent[i] < recent[i+1] for i in range(len(recent)-1)):
                patterns.append("ESCALATION")
        
        # Check for repeated patterns
        if len(self.text_history) >= 3:
            recent_texts = list(self.text_history)[-3:]
            repeated_words = []
            for t in recent_texts:
                words = set(t.split())
                repeated_words.extend(words)
            
            # Check if same words appear multiple times
            from collections import Counter
            word_counts = Counter(repeated_words)
            if any(count >= 3 for count in word_counts.values()):
                patterns.append("REPETITION")
        
        return {
            "patterns": patterns,
            "needs_intervention": distress > 70 or "ESCALATION" in patterns,
            "trend": "worsening" if patterns else "stable",
            "distress_trend": "increasing" if "ESCALATION" in patterns else "stable"
        }
