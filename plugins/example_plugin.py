# plugins/example_plugin.py
from pyterm.core.executor import CommandExecutor

def register_commands(executor):
    @executor.command_handler('example')
    def handle_example(args):
        return {"success": True, "output": "Example plugin working!"}