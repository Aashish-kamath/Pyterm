# pyterm/ai/learning.py
import json
import os
import re
from typing import Dict, List, Any, Optional
from datetime import datetime

class LearningSystem:
    """AI learning system for improving command translations."""
    
    def __init__(self, data_file: str = "learning_data.json"):
        self.data_file = data_file
        self.learning_data = self._load_learning_data()
        self.patterns = self.learning_data.get('patterns', {})
        self.corrections = self.learning_data.get('corrections', [])
        self.usage_stats = self.learning_data.get('usage_stats', {})
    
    def _load_learning_data(self) -> Dict[str, Any]:
        """Load learning data from file."""
        if os.path.exists(self.data_file):
            try:
                with open(self.data_file, 'r') as f:
                    return json.load(f)
            except (json.JSONDecodeError, IOError):
                return {'patterns': {}, 'corrections': [], 'usage_stats': {}}
        return {'patterns': {}, 'corrections': [], 'usage_stats': {}}
    
    def _save_learning_data(self) -> None:
        """Save learning data to file."""
        try:
            with open(self.data_file, 'w') as f:
                json.dump({
                    'patterns': self.patterns,
                    'corrections': self.corrections,
                    'usage_stats': self.usage_stats,
                    'last_updated': datetime.now().isoformat()
                }, f, indent=2)
        except IOError:
            # Silently fail if we can't save learning data
            pass
    
    def learn_from_correction(self, original_text: str, corrected_command: str, user_feedback: Optional[str] = None) -> None:
        """Learn from a user correction."""
        # Record the correction
        correction = {
            'original': original_text,
            'corrected': corrected_command,
            'timestamp': datetime.now().isoformat(),
            'feedback': user_feedback
        }
        
        self.corrections.append(correction)
        
        # Extract patterns from the correction
        self._extract_patterns(original_text, corrected_command)
        
        # Update usage statistics
        self._update_usage_stats(corrected_command)
        
        # Save learning data
        self._save_learning_data()
    
    def _extract_patterns(self, original_text: str, corrected_command: str) -> None:
        """Extract patterns from corrected commands."""
        original_lower = original_text.lower()
        
        # Extract key phrases
        key_phrases = self._extract_key_phrases(original_lower)
        
        # Associate patterns with commands
        for phrase in key_phrases:
            if phrase not in self.patterns:
                self.patterns[phrase] = {}
            
            if corrected_command not in self.patterns[phrase]:
                self.patterns[phrase][corrected_command] = 1
            else:
                self.patterns[phrase][corrected_command] += 1
    
    def _extract_key_phrases(self, text: str) -> List[str]:
        """Extract key phrases from text."""
        # Remove common words
        common_words = {'the', 'a', 'an', 'and', 'or', 'but', 'in', 'on', 'at', 'to', 'for', 'of', 'with', 'by'}
        
        # Tokenize and filter
        words = re.findall(r'\b[a-z]+\b', text.lower())
        key_words = [word for word in words if word not in common_words and len(word) > 2]
        
        # Create phrases (single words and bigrams)
        phrases = set(key_words)
        
        # Add bigrams
        for i in range(len(key_words) - 1):
            bigram = f"{key_words[i]}_{key_words[i+1]}"
            phrases.add(bigram)
        
        return list(phrases)
    
    def _update_usage_stats(self, command: str) -> None:
        """Update command usage statistics."""
        if command not in self.usage_stats:
            self.usage_stats[command] = 1
        else:
            self.usage_stats[command] += 1
    
    def get_suggested_command(self, natural_language: str) -> Optional[str]:
        """Get a suggested command based on learned patterns."""
        natural_lower = natural_language.lower()
        key_phrases = self._extract_key_phrases(natural_lower)
        
        command_scores = {}
        
        # Score commands based on pattern matches
        for phrase in key_phrases:
            if phrase in self.patterns:
                for command, count in self.patterns[phrase].items():
                    if command not in command_scores:
                        command_scores[command] = 0
                    command_scores[command] += count
        
        if not command_scores:
            return None
        
        # Return the command with the highest score
        return max(command_scores.items(), key=lambda x: x[1])[0]
    
    def get_confidence_score(self, natural_language: str, suggested_command: str) -> float:
        """Calculate a confidence score for a suggestion."""
        natural_lower = natural_language.lower()
        key_phrases = self._extract_key_phrases(natural_lower)
        
        total_matches = 0
        total_possible = len(key_phrases)
        
        if total_possible == 0:
            return 0.0
        
        for phrase in key_phrases:
            if phrase in self.patterns and suggested_command in self.patterns[phrase]:
                total_matches += 1
        
        return total_matches / total_possible
    
    def get_most_used_commands(self, limit: int = 10) -> List[Dict[str, Any]]:
        """Get the most frequently used commands."""
        sorted_commands = sorted(
            self.usage_stats.items(), 
            key=lambda x: x[1], 
            reverse=True
        )[:limit]
        
        return [{'command': cmd, 'count': count} for cmd, count in sorted_commands]
    
    def get_learning_stats(self) -> Dict[str, Any]:
        """Get learning system statistics."""
        return {
            'total_corrections': len(self.corrections),
            'total_patterns': len(self.patterns),
            'total_commands_tracked': len(self.usage_stats),
            'most_used_commands': self.get_most_used_commands(5),
            'last_correction': self.corrections[-1] if self.corrections else None
        }
    
    def export_learning_data(self, format: str = 'json') -> str:
        """Export learning data in the specified format."""
        if format == 'json':
            return json.dumps({
                'patterns': self.patterns,
                'corrections': self.corrections,
                'usage_stats': self.usage_stats
            }, indent=2)
        else:
            # Simple text format
            output = []
            output.append("Learning System Data")
            output.append("====================")
            output.append(f"Total corrections: {len(self.corrections)}")
            output.append(f"Total patterns: {len(self.patterns)}")
            output.append(f"Total commands tracked: {len(self.usage_stats)}")
            output.append("")
            output.append("Most used commands:")
            for item in self.get_most_used_commands(10):
                output.append(f"  {item['command']}: {item['count']}")
            
            return '\n'.join(output)
    
    def import_learning_data(self, data: Dict[str, Any]) -> None:
        """Import learning data."""
        if 'patterns' in data:
            self.patterns.update(data['patterns'])
        if 'corrections' in data:
            self.corrections.extend(data['corrections'])
        if 'usage_stats' in data:
            for cmd, count in data['usage_stats'].items():
                if cmd in self.usage_stats:
                    self.usage_stats[cmd] += count
                else:
                    self.usage_stats[cmd] = count
        
        self._save_learning_data()