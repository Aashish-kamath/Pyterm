# pyterm/ai/command_translator.py
from .nlp_processor import NLPProcessor

class CommandTranslator:
    """Translate natural language to terminal commands."""
    
    def __init__(self):
        self.nlp_processor = NLPProcessor()
        self.history = []
    
    def translate(self, natural_language: str) -> str:
        """Translate natural language to terminal command."""
        processed = self.nlp_processor.process_command(natural_language)
        
        if not processed:
            return f"echo 'Could not understand: {natural_language}'"
        
        if processed['type'] == 'direct':
            self.history.append({
                'original': natural_language,
                'translated': processed['command'],
                'type': 'direct'
            })
            return processed['command']
        
        # Process natural language intent
        command = self.nlp_processor.translate_to_command(processed)
        
        if command:
            self.history.append({
                'original': natural_language,
                'translated': command,
                'type': 'translated',
                'intent': processed['intent']
            })
            return command
        else:
            return f"echo 'Could not translate: {natural_language}'"
    
    def get_history(self) -> list:
        """Get translation history."""
        return self.history
    
    def learn_from_feedback(self, original: str, corrected_command: str) -> None:
        """Learn from user feedback to improve translations."""
        # This would ideally integrate with CodeMate AI for learning
        # For now, we'll just store the correction
        self.history.append({
            'original': original,
            'translated': corrected_command,
            'type': 'corrected',
            'learned': True
        })