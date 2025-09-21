# pyterm/cli_terminal.py
import os
import sys
import subprocess
import shlex
import readline
import threading
import time
from typing import List, Dict, Any, Optional, Callable
from datetime import datetime

class CLITerminal:
    """A fully functional CLI terminal implementation."""
    
    def __init__(self):
        self.current_dir = os.getcwd()
        self.history: List[str] = []
        self.history_index = -1
        self.running = True
        self.commands = self._initialize_commands()
        self.aliases = self._initialize_aliases()
        
        # Setup readline for better input handling
        self._setup_readline()
        
        # Load command history
        self._load_history()
    
    def _initialize_commands(self) -> Dict[str, Callable]:
        """Initialize all available commands."""
        return {
            'ls': self._cmd_ls,
            'cd': self._cmd_cd,
            'pwd': self._cmd_pwd,
            'mkdir': self._cmd_mkdir,
            'rm': self._cmd_rm,
            'cp': self._cmd_cp,
            'mv': self._cmd_mv,
            'cat': self._cmd_cat,
            'touch': self._cmd_touch,
            'echo': self._cmd_echo,
            'clear': self._cmd_clear,
            'exit': self._cmd_exit,
            'quit': self._cmd_exit,
            'history': self._cmd_history,
            'ps': self._cmd_ps,
            'kill': self._cmd_kill,
            'whoami': self._cmd_whoami,
            'date': self._cmd_date,
            'find': self._cmd_find,
            'grep': self._cmd_grep,
            'help': self._cmd_help,
        }
    
    def _initialize_aliases(self) -> Dict[str, str]:
        """Initialize command aliases."""
        return {
            'll': 'ls -l',
            'la': 'ls -a',
            '..': 'cd ..',
            '~': 'cd ~',
            'cls': 'clear',
        }
    
    def _setup_readline(self):
        """Set up readline for better input handling."""
        readline.parse_and_bind("tab: complete")
        readline.set_completer(self._complete)
        readline.set_completer_delims(' \t\n;')
    
    def _load_history(self):
        """Load command history from file."""
        history_file = os.path.expanduser("~/.pyterm_history")
        if os.path.exists(history_file):
            try:
                with open(history_file, 'r') as f:
                    self.history = [line.strip() for line in f.readlines()]
                self.history_index = len(self.history)
            except:
                self.history = []
                self.history_index = -1
    
    def _save_history(self):
        """Save command history to file."""
        history_file = os.path.expanduser("~/.pyterm_history")
        try:
            with open(history_file, 'w') as f:
                for command in self.history[-100:]:  # Keep last 100 commands
                    f.write(command + '\n')
        except:
            pass  # Silently fail if we can't save history
    
    def _complete(self, text, state):
        """Auto-completion function."""
        options = [i for i in self.commands.keys() if i.startswith(text)]
        options.extend([i for i in self.aliases.keys() if i.startswith(text)])
        
        # Add file/directory completion
        if ' ' in readline.get_line_buffer():
            # Complete files/directories
            parts = readline.get_line_buffer().split()
            if len(parts) > 0:
                last_part = parts[-1]
                if last_part.startswith(text) or text == '':
                    dir_path = os.path.dirname(last_part) if '/' in last_part else self.current_dir
                    base_name = os.path.basename(last_part) if '/' in last_part else last_part
                    
                    if not os.path.exists(dir_path):
                        dir_path = self.current_dir
                        base_name = last_part
                    
                    try:
                        files = os.listdir(dir_path)
                        options.extend([os.path.join(dir_path, f) for f in files if f.startswith(base_name)])
                    except:
                        pass
        
        if state < len(options):
            return options[state]
        return None
    
    def run(self):
        """Run the terminal."""
        print(f"PyTerm v0.1.0 - Python Command Terminal")
        print(f"Type 'help' for available commands, 'exit' to quit.\n")
        
        while self.running:
            try:
                # Display prompt
                prompt = f"\033[92m{os.getlogin()}@pyterm\033[0m:\033[94m{self.current_dir}\033[0m$ "
                command = input(prompt).strip()
                
                if command:
                    self._execute_command(command)
                    
            except KeyboardInterrupt:
                print("^C")
            except EOFError:
                print("exit")
                self.running = False
            except Exception as e:
                print(f"Error: {e}")
        
        self._save_history()
        print("Goodbye!")
    
    def _execute_command(self, command: str):
        """Execute a command."""
        # Add to history
        if not self.history or self.history[-1] != command:
            self.history.append(command)
        self.history_index = len(self.history)
        
        # Handle aliases
        if command in self.aliases:
            command = self.aliases[command]
        
        # Parse command
        parts = shlex.split(command)
        if not parts:
            return
        
        cmd_name = parts[0]
        args = parts[1:]
        
        # Execute built-in command or external command
        if cmd_name in self.commands:
            self.commands[cmd_name](args)
        else:
            self._execute_external_command(cmd_name, args)
    
    def _execute_external_command(self, command: str, args: List[str]):
        """Execute an external system command."""
        try:
            # Use subprocess to run the command
            result = subprocess.run(
                [command] + args,
                cwd=self.current_dir,
                capture_output=True,
                text=True,
                timeout=30  # 30 second timeout
            )
            
            if result.stdout:
                print(result.stdout)
            if result.stderr:
                print(f"\033[91m{result.stderr}\033[0m")
            if result.returncode != 0:
                print(f"Command failed with exit code {result.returncode}")
                
        except FileNotFoundError:
            print(f"{command}: command not found")
        except subprocess.TimeoutExpired:
            print(f"{command}: command timed out")
        except PermissionError:
            print(f"{command}: permission denied")
        except Exception as e:
            print(f"Error executing {command}: {e}")
    
    # Command implementations
    def _cmd_ls(self, args: List[str]):
        """List directory contents."""
        path = self.current_dir
        show_all = False
        long_format = False
        
        # Parse flags
        for arg in args:
            if arg.startswith('-'):
                if 'a' in arg:
                    show_all = True
                if 'l' in arg:
                    long_format = True
            else:
                path = os.path.join(self.current_dir, arg)
        
        try:
            items = os.listdir(path)
            if not show_all:
                items = [item for item in items if not item.startswith('.')]
            
            if long_format:
                for item in items:
                    item_path = os.path.join(path, item)
                    stat = os.stat(item_path)
                    size = stat.st_size
                    mtime = datetime.fromtimestamp(stat.st_mtime).strftime('%b %d %H:%M')
                    is_dir = os.path.isdir(item_path)
                    
                    if is_dir:
                        print(f"drwxr-xr-x 1 user user {size:6} {mtime} \033[94m{item}\033[0m")
                    else:
                        print(f"-rw-r--r-- 1 user user {size:6} {mtime} {item}")
            else:
                # Group items in columns
                for i, item in enumerate(items):
                    item_path = os.path.join(path, item)
                    is_dir = os.path.isdir(item_path)
                    
                    if is_dir:
                        print(f"\033[94m{item}\033[0m", end='  ')
                    else:
                        print(item, end='  ')
                    
                    if (i + 1) % 4 == 0:
                        print()
                print()
                
        except FileNotFoundError:
            print(f"ls: cannot access '{path}': No such file or directory")
        except PermissionError:
            print(f"ls: cannot open directory '{path}': Permission denied")
    
    def _cmd_cd(self, args: List[str]):
        """Change directory."""
        if not args:
            new_dir = os.path.expanduser("~")
        else:
            new_dir = args[0]
        
        if new_dir == "..":
            new_dir = os.path.dirname(self.current_dir)
        elif new_dir == "-":
            # Go to previous directory (if we had stored it)
            pass  # Not implemented yet
        else:
            if not os.path.isabs(new_dir):
                new_dir = os.path.join(self.current_dir, new_dir)
        
        try:
            if os.path.exists(new_dir) and os.path.isdir(new_dir):
                self.current_dir = os.path.abspath(new_dir)
                os.chdir(self.current_dir)
            else:
                print(f"cd: no such directory: {new_dir}")
        except Exception as e:
            print(f"cd: {e}")
    
    def _cmd_pwd(self, args: List[str]):
        """Print working directory."""
        print(self.current_dir)
    
    def _cmd_mkdir(self, args: List[str]):
        """Create directories."""
        if not args:
            print("mkdir: missing operand")
            return
        
        for dir_name in args:
            dir_path = os.path.join(self.current_dir, dir_name)
            try:
                os.makedirs(dir_path, exist_ok=True)
            except OSError as e:
                print(f"mkdir: cannot create directory '{dir_name}': {e}")
    
    def _cmd_rm(self, args: List[str]):
        """Remove files or directories."""
        if not args:
            print("rm: missing operand")
            return
        
        recursive = False
        force = False
        targets = []
        
        for arg in args:
            if arg == '-r' or arg == '-R':
                recursive = True
            elif arg == '-f':
                force = True
            else:
                targets.append(arg)
        
        if not targets:
            print("rm: missing operand")
            return
        
        for target in targets:
            target_path = os.path.join(self.current_dir, target)
            
            if not os.path.exists(target_path):
                if not force:
                    print(f"rm: cannot remove '{target}': No such file or directory")
                continue
            
            try:
                if os.path.isdir(target_path):
                    if recursive:
                        import shutil
                        shutil.rmtree(target_path)
                    else:
                        print(f"rm: cannot remove '{target}': Is a directory")
                else:
                    os.remove(target_path)
            except Exception as e:
                print(f"rm: cannot remove '{target}': {e}")
    
    def _cmd_cp(self, args: List[str]):
        """Copy files or directories."""
        if len(args) < 2:
            print("cp: missing file operand")
            return
        
        source = args[0]
        destination = args[1]
        
        source_path = os.path.join(self.current_dir, source)
        dest_path = os.path.join(self.current_dir, destination)
        
        try:
            if os.path.isdir(source_path):
                import shutil
                shutil.copytree(source_path, dest_path)
            else:
                import shutil
                shutil.copy2(source_path, dest_path)
        except Exception as e:
            print(f"cp: cannot copy '{source}' to '{destination}': {e}")
    
    def _cmd_mv(self, args: List[str]):
        """Move or rename files or directories."""
        if len(args) < 2:
            print("mv: missing file operand")
            return
        
        source = args[0]
        destination = args[1]
        
        source_path = os.path.join(self.current_dir, source)
        dest_path = os.path.join(self.current_dir, destination)
        
        try:
            import shutil
            shutil.move(source_path, dest_path)
        except Exception as e:
            print(f"mv: cannot move '{source}' to '{destination}': {e}")
    
    def _cmd_cat(self, args: List[str]):
        """Display file contents."""
        if not args:
            print("cat: missing file operand")
            return
        
        for file_name in args:
            file_path = os.path.join(self.current_dir, file_name)
            
            try:
                with open(file_path, 'r') as f:
                    content = f.read()
                    print(content)
            except FileNotFoundError:
                print(f"cat: {file_name}: No such file or directory")
            except IsADirectoryError:
                print(f"cat: {file_name}: Is a directory")
            except Exception as e:
                print(f"cat: {file_name}: {e}")
    
    def _cmd_touch(self, args: List[str]):
        """Create empty files or update timestamps."""
        if not args:
            print("touch: missing file operand")
            return
        
        for file_name in args:
            file_path = os.path.join(self.current_dir, file_name)
            
            try:
                with open(file_path, 'a'):
                    os.utime(file_path, None)
            except Exception as e:
                print(f"touch: cannot touch '{file_name}': {e}")
    
    def _cmd_echo(self, args: List[str]):
        """Display a line of text."""
        print(' '.join(args))
    
    def _cmd_clear(self, args: List[str]):
        """Clear the terminal screen."""
        os.system('cls' if os.name == 'nt' else 'clear')
    
    def _cmd_exit(self, args: List[str]):
        """Exit the terminal."""
        self.running = False
    
    def _cmd_history(self, args: List[str]):
        """Display command history."""
        for i, cmd in enumerate(self.history):
            print(f"{i + 1:4d}  {cmd}")
    
    def _cmd_ps(self, args: List[str]):
        """Report a snapshot of current processes."""
        try:
            import psutil
            processes = []
            for proc in psutil.process_iter(['pid', 'name', 'username', 'cpu_percent', 'memory_percent']):
                try:
                    processes.append(proc.info)
                except (psutil.NoSuchProcess, psutil.AccessDenied, psutil.ZombieProcess):
                    pass
            
            # Sort by PID
            processes.sort(key=lambda x: x['pid'])
            
            print("PID\tNAME\t\tUSER\t\tCPU%\tMEM%")
            print("-" * 50)
            for proc in processes:
                print(f"{proc['pid']}\t{proc['name'][:12]}\t{proc['username'][:8]}\t{proc['cpu_percent']:.1f}\t{proc['memory_percent']:.1f}")
                
        except ImportError:
            print("ps: requires psutil module. Install with: pip install psutil")
    
    def _cmd_kill(self, args: List[str]):
        """Terminate processes."""
        if not args:
            print("kill: usage: kill [-s sigspec | -n signum | -sigspec] pid | jobspec ... or kill -l [sigspec]")
            return
        
        for pid_str in args:
            try:
                pid = int(pid_str)
                os.kill(pid, 9)  # SIGKILL
                print(f"Killed process {pid}")
            except (ValueError, ProcessLookupError, PermissionError) as e:
                print(f"kill: ({pid_str}) - {e}")
    
    def _cmd_whoami(self, args: List[str]):
        """Print effective userid."""
        print(os.getlogin())
    
    def _cmd_date(self, args: List[str]):
        """Display the current date and time."""
        now = datetime.now()
        print(now.strftime("%a %b %d %H:%M:%S %Z %Y"))
    
    def _cmd_find(self, args: List[str]):
        """Search for files in a directory hierarchy."""
        if not args:
            print("find: missing path operand")
            return
        
        path = self.current_dir
        pattern = "*"
        
        if len(args) == 1:
            pattern = args[0]
        elif len(args) >= 2:
            path = args[0]
            pattern = args[1]
        
        if not os.path.isabs(path):
            path = os.path.join(self.current_dir, path)
        
        try:
            import fnmatch
            matches = []
            for root, dirs, files in os.walk(path):
                for name in files:
                    if fnmatch.fnmatch(name, pattern):
                        matches.append(os.path.join(root, name))
            
            for match in matches:
                print(match)
                
        except Exception as e:
            print(f"find: {e}")
    
    def _cmd_grep(self, args: List[str]):
        """Print lines matching a pattern."""
        if len(args) < 1:
            print("grep: missing pattern operand")
            return
        
        pattern = args[0]
        files = args[1:] if len(args) > 1 else []
        
        if not files:
            # Read from stdin
            try:
                import re
                regex = re.compile(pattern)
                line = input()
                if regex.search(line):
                    print(line)
            except:
                pass
        else:
            # Read from files
            for file_name in files:
                file_path = os.path.join(self.current_dir, file_name)
                
                try:
                    with open(file_path, 'r') as f:
                        import re
                        regex = re.compile(pattern)
                        for i, line in enumerate(f, 1):
                            if regex.search(line):
                                print(f"{file_name}:{i}:{line.strip()}")
                except FileNotFoundError:
                    print(f"grep: {file_name}: No such file or directory")
                except Exception as e:
                    print(f"grep: {file_name}: {e}")
    
    def _cmd_help(self, args: List[str]):
        """Display help information."""
        help_text = """
PyTerm - Python Command Terminal

Built-in commands:
  ls [dir]       - List directory contents
  cd [dir]       - Change directory
  pwd            - Print working directory
  mkdir dir...   - Create directories
  rm file...     - Remove files/directories
  cp src dest    - Copy files/directories
  mv src dest    - Move/rename files/directories
  cat file...    - Display file contents
  touch file...  - Create empty files
  echo text...   - Display a line of text
  clear          - Clear the terminal screen
  history        - Display command history
  ps             - Show running processes
  kill pid...    - Terminate processes
  whoami         - Print effective userid
  date           - Display current date/time
  find [path] pattern - Search for files
  grep pattern [file...] - Search for pattern in files
  help           - Display this help
  exit, quit     - Exit the terminal

Aliases:
  ll            - ls -l
  la            - ls -a
  ..            - cd ..
  ~             - cd ~
  cls           - clear

External commands are also supported.
"""
        print(help_text)


def main():
    """Main entry point for the CLI terminal."""
    terminal = CLITerminal()
    terminal.run()

if __name__ == "__main__":
    main()