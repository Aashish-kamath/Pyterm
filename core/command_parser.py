# pyterm/core/command_parser.py
import shlex
import re
from typing import List, Dict, Tuple, Optional

class CommandParser:
    """Parse and validate terminal commands."""
    
    def __init__(self):
        self.valid_commands = {
            'file_ops': ['ls', 'cd', 'pwd', 'mkdir', 'rm', 'cp', 'mv', 'touch', 'cat'],
            'system_ops': ['ps', 'top', 'kill', 'cpu', 'mem', 'disk'],
            'info_ops': ['help', 'history', 'clear', 'exit']
        }
        
        # Command patterns for AI translation
        self.command_patterns = {
            'list_files': r'(list|show|display).*(files|documents|folders|directories)',
            'change_dir': r'(change|go|navigate|move).*(directory|folder|dir)',
            'create_dir': r'(create|make|add).*(directory|folder|dir)',
            'remove_file': r'(remove|delete|erase).*(file|document)',
            'show_processes': r'(show|display|list).*(processes|programs|apps)',
            'system_info': r'(show|display|check).*(system|computer|memory|cpu|disk)'
        }
    
    def parse_command(self, command_string: str) -> Tuple[str, List[str]]:
        """Parse a command string into command and arguments."""
        try:
            parts = shlex.split(command_string)
            if not parts:
                return "", []
            return parts[0], parts[1:]
        except ValueError:
            return "", []
    
    def is_valid_command(self, command: str) -> bool:
        """Check if a command is valid."""
        for category in self.valid_commands.values():
            if command in category:
                return True
        return False
    
    def suggest_commands(self, partial_command: str) -> List[str]:
        """Suggest commands based on partial input."""
        suggestions = []
        for category in self.valid_commands.values():
            for cmd in category:
                if cmd.startswith(partial_command):
                    suggestions.append(cmd)
        return suggestions
    
    def extract_natural_language_intent(self, text: str) -> Optional[Dict]:
        """Extract intent from natural language input."""
        text = text.lower()
        
        for intent, pattern in self.command_patterns.items():
            if re.search(pattern, text):
                return {"intent": intent, "text": text}
        
        return None