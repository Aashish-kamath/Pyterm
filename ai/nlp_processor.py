# pyterm/ai/nlp_processor.py
import re
from typing import Dict, List, Optional

class NLPProcessor:
    """Process natural language commands using CodeMate AI integration."""
    
    def __init__(self):
        self.patterns = {
            'list_files': [
                r'(show|list|display).*(files|documents)',
                r'what.*files.*here',
                r'what.*in.*(folder|directory)',
                r'see.*files',
                r'contents.*of.*(folder|directory)'
            ],
            'change_directory': [
                r'(go|change|navigate|move).*(to|into).*(folder|directory)',
                r'open.*(folder|directory)',
                r'cd.*to',
                r'navigate.*to'
            ],
            'create_directory': [
                r'(create|make|add).*(folder|directory)',
                r'new.*(folder|directory)',
                r'mkdir'
            ],
            'create_file': [
                r'(create|make|add).*file',
                r'new.*file',
                r'touch'
            ],
            'read_file': [
                r'(show|display|read|view).*file',
                r'what.*in.*file',
                r'contents.*of.*file',
                r'cat'
            ],
            'system_info': [
                r'(show|display|what).*(system|computer)',
                r'how.*much.*(memory|cpu|disk)',
                r'system.*info',
                r'computer.*stats'
            ],
            'process_info': [
                r'(show|display|what).*processes',
                r'running.*programs',
                r'what.*using.*(cpu|memory)',
                r'ps|top'
            ]
        }
        
        self.extraction_patterns = {
            'directory_name': r'(folder|directory)\s+(?:called|named)?\s*[\'"]([^\'"]+)[\'"]',
            'file_name': r'file\s+(?:called|named)?\s*[\'"]([^\'"]+)[\'"]',
            'path': r'[\'"]([^\'"]+)[\'"]'
        }
    
    def process_command(self, text: str) -> Optional[Dict]:
        """Process natural language command and return structured command."""
        text = text.lower().strip()
        
        # Check for exact command matches first
        if self._is_direct_command(text):
            return {'command': text, 'type': 'direct'}
        
        # Try to match patterns
        for intent, patterns in self.patterns.items():
            for pattern in patterns:
                if re.search(pattern, text):
                    extracted = self._extract_parameters(text, intent)
                    return {
                        'intent': intent,
                        'parameters': extracted,
                        'original_text': text
                    }
        
        return None
    
    def _is_direct_command(self, text: str) -> bool:
        """Check if text is already a direct command."""
        # Simple check for common command prefixes
        direct_indicators = ['ls', 'cd', 'pwd', 'mkdir', 'rm', 'cp', 'mv', 'cat', 
                            'ps', 'top', 'kill', 'cpu', 'mem', 'disk', 'help']
        
        return any(text.startswith(indicator) for indicator in direct_indicators)
    
    def _extract_parameters(self, text: str, intent: str) -> Dict:
        """Extract parameters from natural language text."""
        params = {}
        
        if intent in ['change_directory', 'create_directory']:
            # Try to extract directory name
            dir_match = re.search(self.extraction_patterns['directory_name'], text)
            path_match = re.search(self.extraction_patterns['path'], text)
            
            if dir_match:
                params['path'] = dir_match.group(2)
            elif path_match:
                params['path'] = path_match.group(1)
            else:
                # Fallback: try to extract any quoted text
                quoted = re.findall(r'[\'"]([^\'"]+)[\'"]', text)
                if quoted:
                    params['path'] = quoted[0]
        
        elif intent in ['create_file', 'read_file']:
            # Try to extract file name
            file_match = re.search(self.extraction_patterns['file_name'], text)
            path_match = re.search(self.extraction_patterns['path'], text)
            
            if file_match:
                params['file'] = file_match.group(2)
            elif path_match:
                params['file'] = path_match.group(1)
            else:
                # Fallback: try to extract any quoted text
                quoted = re.findall(r'[\'"]([^\'"]+)[\'"]', text)
                if quoted:
                    params['file'] = quoted[0]
        
        return params
    
    def translate_to_command(self, processed: Dict) -> str:
        """Translate processed intent to actual terminal command."""
        intent = processed['intent']
        params = processed['parameters']
        
        if intent == 'list_files':
            path = params.get('path', '')
            return f"ls {path}" if path else "ls"
        
        elif intent == 'change_directory':
            path = params.get('path', '')
            return f"cd {path}" if path else "cd"
        
        elif intent == 'create_directory':
            path = params.get('path', '')
            return f"mkdir {path}" if path else "mkdir"
        
        elif intent == 'create_file':
            file = params.get('file', '')
            return f"touch {file}" if file else "touch"
        
        elif intent == 'read_file':
            file = params.get('file', '')
            return f"cat {file}" if file else "cat"
        
        elif intent == 'system_info':
            return "top"
        
        elif intent == 'process_info':
            return "ps"
        
        return ""
# Add this to pyterm/ai/nlp_processor.py
from pyterm.ai.learning import LearningSystem

class NLPProcessor:
    def __init__(self):
        self.learning_system = LearningSystem()
        # ... rest of initialization
    
    def process_command(self, text: str) -> Optional[Dict]:
        """Use learning system to improve suggestions."""
        # First try direct processing
        result = self._process_direct(text)
        if result:
            return result
        
        # Then try learning-based suggestions
        suggested_command = self.learning_system.get_suggested_command(text)
        if suggested_command:
            confidence = self.learning_system.get_confidence_score(text, suggested_command)
            if confidence > 0.3:  # Minimum confidence threshold
                return {
                    'intent': 'learned_suggestion',
                    'command': suggested_command,
                    'confidence': confidence,
                    'original_text': text
                }
        
        return None