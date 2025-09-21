# pyterm/core/executor.py
import os
import shutil
import subprocess
import psutil
from typing import Dict, Any, List, Tuple

class CommandExecutor:
    """Execute terminal commands."""
    
    def __init__(self):
        self.current_dir = os.getcwd()
        self.command_handlers = {
            'ls': self._handle_ls,
            'cd': self._handle_cd,
            'pwd': self._handle_pwd,
            'mkdir': self._handle_mkdir,
            'rm': self._handle_rm,
            'cp': self._handle_cp,
            'mv': self._handle_mv,
            'touch': self._handle_touch,
            'cat': self._handle_cat,
            'ps': self._handle_ps,
            'top': self._handle_top,
            'kill': self._handle_kill,
            'cpu': self._handle_cpu,
            'mem': self._handle_mem,
            'disk': self._handle_disk,
            'help': self._handle_help,
        }
    
    def execute(self, command: str, args: List[str]) -> Dict[str, Any]:
        """Execute a command with arguments."""
        if command not in self.command_handlers:
            return {
                "success": False,
                "output": f"Command not found: {command}",
                "error": True
            }
        
        try:
            return self.command_handlers[command](args)
        except Exception as e:
            return {
                "success": False,
                "output": f"Error executing {command}: {str(e)}",
                "error": True
            }
    
    def _handle_ls(self, args: List[str]) -> Dict[str, Any]:
        """List directory contents."""
        path = self.current_dir
        if args:
            path = os.path.join(self.current_dir, args[0])
        
        try:
            items = os.listdir(path)
            # Format with details
            detailed_items = []
            for item in items:
                item_path = os.path.join(path, item)
                stat = os.stat(item_path)
                detailed_items.append({
                    'name': item,
                    'size': stat.st_size,
                    'is_dir': os.path.isdir(item_path),
                    'modified': stat.st_mtime
                })
            
            return {
                "success": True,
                "output": detailed_items,
                "error": False
            }
        except FileNotFoundError:
            return {
                "success": False,
                "output": f"Directory not found: {path}",
                "error": True
            }
    
    def _handle_cd(self, args: List[str]) -> Dict[str, Any]:
        """Change directory."""
        if not args:
            return {
                "success": True,
                "output": self.current_dir,
                "error": False
            }
        
        new_dir = args[0]
        if new_dir == "..":
            self.current_dir = os.path.dirname(self.current_dir)
        elif new_dir == "~":
            self.current_dir = os.path.expanduser("~")
        else:
            if os.path.isabs(new_dir):
                target_dir = new_dir
            else:
                target_dir = os.path.join(self.current_dir, new_dir)
            
            if os.path.exists(target_dir) and os.path.isdir(target_dir):
                self.current_dir = target_dir
            else:
                return {
                    "success": False,
                    "output": f"Directory not found: {target_dir}",
                    "error": True
                }
        
        return {
            "success": True,
            "output": self.current_dir,
            "error": False
        }
    
    def _handle_pwd(self, args: List[str]) -> Dict[str, Any]:
        """Print working directory."""
        return {
            "success": True,
            "output": self.current_dir,
            "error": False
        }
    
    def _handle_mkdir(self, args: List[str]) -> Dict[str, Any]:
        """Create a new directory."""
        if not args:
            return {
                "success": False,
                "output": "mkdir: missing operand",
                "error": True
            }
        
        for dir_name in args:
            dir_path = os.path.join(self.current_dir, dir_name)
            try:
                os.makedirs(dir_path, exist_ok=True)
            except OSError as e:
                return {
                    "success": False,
                    "output": f"mkdir: cannot create directory '{dir_name}': {str(e)}",
                    "error": True
                }
        
        return {
            "success": True,
            "output": f"Created directory(s): {', '.join(args)}",
            "error": False
        }
    
    def _handle_rm(self, args: List[str]) -> Dict[str, Any]:
        """Remove files or directories."""
        if not args:
            return {
                "success": False,
                "output": "rm: missing operand",
                "error": True
            }
        
        recursive = '-r' in args or '-rf' in args
        # Filter out flags
        targets = [arg for arg in args if not arg.startswith('-')]
        
        for target in targets:
            target_path = os.path.join(self.current_dir, target)
            try:
                if os.path.isdir(target_path):
                    if recursive:
                        shutil.rmtree(target_path)
                    else:
                        return {
                            "success": False,
                            "output": f"rm: {target} is a directory (use -r flag)",
                            "error": True
                        }
                else:
                    os.remove(target_path)
            except OSError as e:
                return {
                    "success": False,
                    "output": f"rm: cannot remove '{target}': {str(e)}",
                    "error": True
                }
        
        return {
            "success": True,
            "output": f"Removed: {', '.join(targets)}",
            "error": False
        }
    
    def _handle_cp(self, args: List[str]) -> Dict[str, Any]:
        """Copy files or directories."""
        if len(args) < 2:
            return {
                "success": False,
                "output": "cp: missing file operands",
                "error": True
            }
        
        source = args[0]
        destination = args[1]
        
        source_path = os.path.join(self.current_dir, source)
        dest_path = os.path.join(self.current_dir, destination)
        
        try:
            if os.path.isdir(source_path):
                shutil.copytree(source_path, dest_path)
            else:
                shutil.copy2(source_path, dest_path)
            
            return {
                "success": True,
                "output": f"Copied {source} to {destination}",
                "error": False
            }
        except OSError as e:
            return {
                "success": False,
                "output": f"cp: cannot copy '{source}' to '{destination}': {str(e)}",
                "error": True
            }
    
    def _handle_mv(self, args: List[str]) -> Dict[str, Any]:
        """Move or rename files or directories."""
        if len(args) < 2:
            return {
                "success": False,
                "output": "mv: missing file operands",
                "error": True
            }
        
        source = args[0]
        destination = args[1]
        
        source_path = os.path.join(self.current_dir, source)
        dest_path = os.path.join(self.current_dir, destination)
        
        try:
            shutil.move(source_path, dest_path)
            return {
                "success": True,
                "output": f"Moved {source} to {destination}",
                "error": False
            }
        except OSError as e:
            return {
                "success": False,
                "output": f"mv: cannot move '{source}' to '{destination}': {str(e)}",
                "error": True
            }
    
    def _handle_touch(self, args: List[str]) -> Dict[str, Any]:
        """Create empty file(s)."""
        if not args:
            return {
                "success": False,
                "output": "touch: missing file operand",
                "error": True
            }
        
        for file_name in args:
            file_path = os.path.join(self.current_dir, file_name)
            try:
                with open(file_path, 'a'):
                    os.utime(file_path, None)
            except OSError as e:
                return {
                    "success": False,
                    "output": f"touch: cannot create '{file_name}': {str(e)}",
                    "error": True
                }
        
        return {
            "success": True,
            "output": f"Created file(s): {', '.join(args)}",
            "error": False
        }
    
    def _handle_cat(self, args: List[str]) -> Dict[str, Any]:
        """Display file contents."""
        if not args:
            return {
                "success": False,
                "output": "cat: missing file operand",
                "error": True
            }
        
        contents = []
        for file_name in args:
            file_path = os.path.join(self.current_dir, file_name)
            try:
                with open(file_path, 'r') as f:
                    contents.append({
                        'file': file_name,
                        'content': f.read()
                    })
            except OSError as e:
                return {
                    "success": False,
                    "output": f"cat: cannot read '{file_name}': {str(e)}",
                    "error": True
                }
        
        return {
            "success": True,
            "output": contents,
            "error": False
        }
    
    def _handle_ps(self, args: List[str]) -> Dict[str, Any]:
        """Show running processes."""
        processes = []
        for proc in psutil.process_iter(['pid', 'name', 'username', 'cpu_percent', 'memory_info']):
            try:
                processes.append({
                    'pid': proc.info['pid'],
                    'name': proc.info['name'],
                    'user': proc.info['username'],
                    'cpu': proc.info['cpu_percent'],
                    'memory': proc.info['memory_info'].rss if proc.info['memory_info'] else 0
                })
            except (psutil.NoSuchProcess, psutil.AccessDenied, psutil.ZombieProcess):
                pass
        
        # Sort by CPU usage descending
        processes.sort(key=lambda x: x['cpu'], reverse=True)
        
        return {
            "success": True,
            "output": processes,
            "error": False
        }
    
    def _handle_top(self, args: List[str]) -> Dict[str, Any]:
        """Show system overview (like top command)."""
        cpu_percent = psutil.cpu_percent(interval=1)
        memory = psutil.virtual_memory()
        disk = psutil.disk_usage('/')
        
        processes = []
        for proc in psutil.process_iter(['pid', 'name', 'cpu_percent', 'memory_percent']):
            try:
                processes.append({
                    'pid': proc.info['pid'],
                    'name': proc.info['name'],
                    'cpu': proc.info['cpu_percent'],
                    'memory': proc.info['memory_percent']
                })
            except (psutil.NoSuchProcess, psutil.AccessDenied, psutil.ZombieProcess):
                pass
        
        # Get top 10 processes by CPU
        processes.sort(key=lambda x: x['cpu'], reverse=True)
        top_processes = processes[:10]
        
        return {
            "success": True,
            "output": {
                'cpu': cpu_percent,
                'memory': {
                    'total': memory.total,
                    'available': memory.available,
                    'percent': memory.percent,
                    'used': memory.used
                },
                'disk': {
                    'total': disk.total,
                    'used': disk.used,
                    'free': disk.free,
                    'percent': disk.percent
                },
                'processes': top_processes
            },
            "error": False
        }
    
    def _handle_kill(self, args: List[str]) -> Dict[str, Any]:
        """Kill processes."""
        if not args:
            return {
                "success": False,
                "output": "kill: usage: kill [-s sigspec | -n signum | -sigspec] pid | jobspec ... or kill -l [sigspec]",
                "error": True
            }
        
        # Simple implementation - just kill by PID
        for pid_str in args:
            try:
                pid = int(pid_str)
                os.kill(pid, 9)  # SIGKILL
            except (ValueError, ProcessLookupError, PermissionError) as e:
                return {
                    "success": False,
                    "output": f"kill: ({pid_str}) - {str(e)}",
                    "error": True
                }
        
        return {
            "success": True,
            "output": f"Killed process(es): {', '.join(args)}",
            "error": False
        }
    
    def _handle_cpu(self, args: List[str]) -> Dict[str, Any]:
        """Show CPU information."""
        cpu_count = psutil.cpu_count()
        cpu_percent = psutil.cpu_percent(interval=1, percpu=True)
        cpu_freq = psutil.cpu_freq()
        
        return {
            "success": True,
            "output": {
                'count': cpu_count,
                'usage_per_core': cpu_percent,
                'frequency': {
                    'current': cpu_freq.current if cpu_freq else 'N/A',
                    'min': cpu_freq.min if cpu_freq else 'N/A',
                    'max': cpu_freq.max if cpu_freq else 'N/A'
                }
            },
            "error": False
        }
    
    def _handle_mem(self, args: List[str]) -> Dict[str, Any]:
        """Show memory information."""
        memory = psutil.virtual_memory()
        swap = psutil.swap_memory()
        
        return {
            "success": True,
            "output": {
                'virtual': {
                    'total': memory.total,
                    'available': memory.available,
                    'used': memory.used,
                    'percent': memory.percent
                },
                'swap': {
                    'total': swap.total,
                    'used': swap.used,
                    'free': swap.free,
                    'percent': swap.percent
                }
            },
            "error": False
        }
    
    def _handle_disk(self, args: List[str]) -> Dict[str, Any]:
        """Show disk information."""
        partitions = psutil.disk_partitions()
        disk_info = []
        
        for partition in partitions:
            try:
                usage = psutil.disk_usage(partition.mountpoint)
                disk_info.append({
                    'device': partition.device,
                    'mountpoint': partition.mountpoint,
                    'fstype': partition.fstype,
                    'total': usage.total,
                    'used': usage.used,
                    'free': usage.free,
                    'percent': usage.percent
                })
            except PermissionError:
                # Skip partitions that require special permissions
                continue
        
        return {
            "success": True,
            "output": disk_info,
            "error": False
        }
    
    def _handle_help(self, args: List[str]) -> Dict[str, Any]:
        """Show help information."""
        help_text = """
PyTerm - Python-Based Command Terminal

Available commands:
  
File Operations:
  ls [dir]       - List directory contents
  cd [dir]       - Change directory
  pwd            - Print working directory
  mkdir dir...   - Create directories
  rm file...     - Remove files/directories (use -r for directories)
  cp src dest    - Copy files/directories
  mv src dest    - Move/rename files/directories
  touch file...  - Create empty files
  cat file...    - Display file contents

System Operations:
  ps             - Show running processes
  top            - Show system overview
  kill pid...    - Kill processes
  cpu            - Show CPU information
  mem            - Show memory information
  disk           - Show disk information

Other:
  help           - Show this help
  history        - Show command history
  clear          - Clear the terminal
  exit           - Exit the terminal

AI Features:
  Type natural language commands like:
  - "Show me all text files in this folder"
  - "Create a new directory called projects"
  - "What's using my CPU right now?"
"""
        return {
            "success": True,
            "output": help_text,
            "error": False
        }
# Add this to pyterm/core/executor.py
from pyterm.core.filesystem import FileSystemManager

class CommandExecutor:
    def __init__(self):
        self.current_dir = os.getcwd()
        self.fs_manager = FileSystemManager()
        # ... rest of initialization
        
    def _handle_ls(self, args: List[str]) -> Dict[str, Any]:
        """Use filesystem manager for ls command."""
        return self.fs_manager.execute_operation('list', args)

# Add this to pyterm/core/executor.py
from pyterm.plugins.network_tools import NetworkTools

class CommandExecutor:
    def __init__(self):
        self.current_dir = os.getcwd()
        self.command_handlers = {
            # ... existing handlers
        }
        
        # Initialize and register network tools
        self.network_tools = NetworkTools()
        self._register_network_handlers()
    
    def _register_network_handlers(self):
        """Register network tool handlers."""
        network_handlers = self.network_tools.get_handlers()
        for cmd, handler in network_handlers.items():
            self.command_handlers[cmd] = handler
    
    # ... rest of the class remains the same
    # Update other file operations to use filesystem manage