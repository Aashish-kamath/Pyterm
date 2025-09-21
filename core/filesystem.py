# pyterm/core/filesystem.py
import os
import shutil
import stat
import glob
import fnmatch
from typing import Dict, List, Any, Optional
from datetime import datetime

class FileSystemManager:
    """Enhanced filesystem operations with advanced features."""
    
    def __init__(self):
        self.current_dir = os.getcwd()
        self.file_operations = {
            'list': self._list_files,
            'create': self._create_file,
            'delete': self._delete_file,
            'copy': self._copy_file,
            'move': self._move_file,
            'rename': self._rename_file,
            'read': self._read_file,
            'write': self._write_file,
            'info': self._get_file_info,
            'search': self._search_files,
            'compress': self._compress_files,
            'extract': self._extract_archive,
        }
    
    def execute_operation(self, operation: str, args: List[str]) -> Dict[str, Any]:
        """Execute a filesystem operation."""
        if operation not in self.file_operations:
            return {
                "success": False,
                "output": f"Unknown filesystem operation: {operation}",
                "error": True
            }
        
        try:
            return self.file_operations[operation](args)
        except Exception as e:
            return {
                "success": False,
                "output": f"Error executing {operation}: {str(e)}",
                "error": True
            }
    
    def _list_files(self, args: List[str]) -> Dict[str, Any]:
        """List files with detailed information."""
        path = self.current_dir
        if args:
            path = os.path.join(self.current_dir, args[0])
        
        try:
            items = os.listdir(path)
            detailed_items = []
            
            for item in items:
                item_path = os.path.join(path, item)
                stat_info = os.stat(item_path)
                
                # Get file permissions
                permissions = stat.filemode(stat_info.st_mode)
                
                # Get file type
                if os.path.isdir(item_path):
                    file_type = "directory"
                    size = self._get_directory_size(item_path)
                else:
                    file_type = "file"
                    size = stat_info.st_size
                
                detailed_items.append({
                    'name': item,
                    'type': file_type,
                    'size': size,
                    'permissions': permissions,
                    'owner': stat_info.st_uid,
                    'group': stat_info.st_gid,
                    'modified': datetime.fromtimestamp(stat_info.st_mtime).isoformat(),
                    'accessed': datetime.fromtimestamp(stat_info.st_atime).isoformat(),
                    'created': datetime.fromtimestamp(stat_info.st_ctime).isoformat()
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
        except PermissionError:
            return {
                "success": False,
                "output": f"Permission denied: {path}",
                "error": True
            }
    
    def _get_directory_size(self, path: str) -> int:
        """Calculate the total size of a directory."""
        total_size = 0
        for dirpath, dirnames, filenames in os.walk(path):
            for filename in filenames:
                filepath = os.path.join(dirpath, filename)
                try:
                    total_size += os.path.getsize(filepath)
                except (OSError, FileNotFoundError):
                    continue
        return total_size
    
    def _create_file(self, args: List[str]) -> Dict[str, Any]:
        """Create a new file with optional content."""
        if not args:
            return {
                "success": False,
                "output": "create: missing filename operand",
                "error": True
            }
        
        filename = args[0]
        content = args[1] if len(args) > 1 else ""
        filepath = os.path.join(self.current_dir, filename)
        
        try:
            with open(filepath, 'w') as f:
                f.write(content)
            
            return {
                "success": True,
                "output": f"Created file: {filename}",
                "error": False
            }
            
        except IOError as e:
            return {
                "success": False,
                "output": f"create: error creating file: {str(e)}",
                "error": True
            }
    
    def _delete_file(self, args: List[str]) -> Dict[str, Any]:
        """Delete files or directories."""
        if not args:
            return {
                "success": False,
                "output": "delete: missing filename operand",
                "error": True
            }
        
        recursive = '-r' in args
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
                            "output": f"delete: {target} is a directory (use -r flag)",
                            "error": True
                        }
                else:
                    os.remove(target_path)
                    
            except FileNotFoundError:
                return {
                    "success": False,
                    "output": f"delete: {target} not found",
                    "error": True
                }
            except PermissionError:
                return {
                    "success": False,
                    "output": f"delete: permission denied: {target}",
                    "error": True
                }
        
        return {
            "success": True,
            "output": f"Deleted: {', '.join(targets)}",
            "error": False
        }
    
    def _copy_file(self, args: List[str]) -> Dict[str, Any]:
        """Copy files or directories."""
        if len(args) < 2:
            return {
                "success": False,
                "output": "copy: missing source or destination operand",
                "error": True
            }
        
        source = args[0]
        destination = args[1]
        recursive = '-r' in args
        
        source_path = os.path.join(self.current_dir, source)
        dest_path = os.path.join(self.current_dir, destination)
        
        try:
            if os.path.isdir(source_path):
                if recursive:
                    shutil.copytree(source_path, dest_path)
                else:
                    return {
                        "success": False,
                        "output": f"copy: {source} is a directory (use -r flag)",
                        "error": True
                    }
            else:
                shutil.copy2(source_path, dest_path)
            
            return {
                "success": True,
                "output": f"Copied {source} to {destination}",
                "error": False
            }
            
        except FileNotFoundError:
            return {
                "success": False,
                "output": f"copy: {source} not found",
                "error": True
            }
        except PermissionError:
            return {
                "success": False,
                "output": f"copy: permission denied",
                "error": True
            }
    
    def _move_file(self, args: List[str]) -> Dict[str, Any]:
        """Move or rename files or directories."""
        if len(args) < 2:
            return {
                "success": False,
                "output": "move: missing source or destination operand",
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
            
        except FileNotFoundError:
            return {
                "success": False,
                "output": f"move: {source} not found",
                "error": True
            }
        except PermissionError:
            return {
                "success": False,
                "output": f"move: permission denied",
                "error": True
            }
    
    def _rename_file(self, args: List[str]) -> Dict[str, Any]:
        """Rename a file or directory."""
        if len(args) < 2:
            return {
                "success": False,
                "output": "rename: missing oldname or newname operand",
                "error": True
            }
        
        # This is essentially the same as move
        return self._move_file(args)
    
    def _read_file(self, args: List[str]) -> Dict[str, Any]:
        """Read file contents with various options."""
        if not args:
            return {
                "success": False,
                "output": "read: missing filename operand",
                "error": True
            }
        
        filename = args[0]
        lines = None
        if len(args) > 1 and args[1].isdigit():
            lines = int(args[1])
        
        filepath = os.path.join(self.current_dir, filename)
        
        try:
            with open(filepath, 'r') as f:
                if lines:
                    content = ''.join([next(f) for _ in range(lines)])
                else:
                    content = f.read()
            
            return {
                "success": True,
                "output": content,
                "error": False
            }
            
        except FileNotFoundError:
            return {
                "success": False,
                "output": f"read: {filename} not found",
                "error": True
            }
        except PermissionError:
            return {
                "success": False,
                "output": f"read: permission denied: {filename}",
                "error": True
            }
    
    def _write_file(self, args: List[str]) -> Dict[str, Any]:
        """Write content to a file with various modes."""
        if len(args) < 2:
            return {
                "success": False,
                "output": "write: missing filename or content operand",
                "error": True
            }
        
        filename = args[0]
        content = ' '.join(args[1:])
        append = '-a' in args
        filepath = os.path.join(self.current_dir, filename)
        
        try:
            mode = 'a' if append else 'w'
            with open(filepath, mode) as f:
                f.write(content + '\n')
            
            return {
                "success": True,
                "output": f"Written to {filename}",
                "error": False
            }
            
        except IOError as e:
            return {
                "success": False,
                "output": f"write: error writing to file: {str(e)}",
                "error": True
            }
    
    def _get_file_info(self, args: List[str]) -> Dict[str, Any]:
        """Get detailed information about a file or directory."""
        if not args:
            return {
                "success": False,
                "output": "info: missing filename operand",
                "error": True
            }
        
        filename = args[0]
        filepath = os.path.join(self.current_dir, filename)
        
        try:
            stat_info = os.stat(filepath)
            
            info = {
                'name': filename,
                'path': filepath,
                'type': 'directory' if os.path.isdir(filepath) else 'file',
                'size': stat_info.st_size,
                'permissions': stat.filemode(stat_info.st_mode),
                'owner': stat_info.st_uid,
                'group': stat_info.st_gid,
                'modified': datetime.fromtimestamp(stat_info.st_mtime).isoformat(),
                'accessed': datetime.fromtimestamp(stat_info.st_atime).isoformat(),
                'created': datetime.fromtimestamp(stat_info.st_ctime).isoformat(),
                'inode': stat_info.st_ino,
                'device': stat_info.st_dev,
            }
            
            if os.path.isdir(filepath):
                info['item_count'] = len(os.listdir(filepath))
                info['total_size'] = self._get_directory_size(filepath)
            
            return {
                "success": True,
                "output": info,
                "error": False
            }
            
        except FileNotFoundError:
            return {
                "success": False,
                "output": f"info: {filename} not found",
                "error": True
            }
        except PermissionError:
            return {
                "success": False,
                "output": f"info: permission denied: {filename}",
                "error": True
            }
    
    def _search_files(self, args: List[str]) -> Dict[str, Any]:
        """Search for files matching a pattern."""
        if not args:
            return {
                "success": False,
                "output": "search: missing pattern operand",
                "error": True
            }
        
        pattern = args[0]
        recursive = '-r' in args
        case_insensitive = '-i' in args
        
        matches = []
        
        try:
            if recursive:
                # Recursive search
                for root, dirs, files in os.walk(self.current_dir):
                    for file in files:
                        if case_insensitive:
                            match = fnmatch.fnmatch(file.lower(), pattern.lower())
                        else:
                            match = fnmatch.fnmatch(file, pattern)
                        
                        if match:
                            matches.append(os.path.join(root, file))
            else:
                # Non-recursive search
                for file in os.listdir(self.current_dir):
                    if case_insensitive:
                        match = fnmatch.fnmatch(file.lower(), pattern.lower())
                    else:
                        match = fnmatch.fnmatch(file, pattern)
                    
                    if match:
                        matches.append(os.path.join(self.current_dir, file))
            
            return {
                "success": True,
                "output": matches,
                "error": False
            }
            
        except Exception as e:
            return {
                "success": False,
                "output": f"search: error: {str(e)}",
                "error": True
            }
    
    def _compress_files(self, args: List[str]) -> Dict[str, Any]:
        """Compress files or directories into an archive."""
        if not args:
            return {
                "success": False,
                "output": "compress: missing files operand",
                "error": True
            }
        
        # This would require additional libraries like zipfile or tarfile
        # For now, we'll return a message indicating this feature is not implemented
        return {
            "success": False,
            "output": "compress: archive functionality not implemented in this version",
            "error": True
        }
    
    def _extract_archive(self, args: List[str]) -> Dict[str, Any]:
        """Extract files from an archive."""
        if not args:
            return {
                "success": False,
                "output": "extract: missing archive operand",
                "error": True
            }
        
        # This would require additional libraries like zipfile or tarfile
        # For now, we'll return a message indicating this feature is not implemented
        return {
            "success": False,
            "output": "extract: archive functionality not implemented in this version",
            "error": True
        }
    
    def change_directory(self, path: str) -> Dict[str, Any]:
        """Change the current working directory."""
        try:
            if path == "..":
                self.current_dir = os.path.dirname(self.current_dir)
            elif path == "~":
                self.current_dir = os.path.expanduser("~")
            else:
                if os.path.isabs(path):
                    target_dir = path
                else:
                    target_dir = os.path.join(self.current_dir, path)
                
                if os.path.exists(target_dir) and os.path.isdir(target_dir):
                    self.current_dir = target_dir
                else:
                    return {
                        "success": False,
                        "output": f"cd: {target_dir}: No such directory",
                        "error": True
                    }
            
            return {
                "success": True,
                "output": self.current_dir,
                "error": False
            }
            
        except Exception as e:
            return {
                "success": False,
                "output": f"cd: error: {str(e)}",
                "error": True
            }
    
    def get_current_directory(self) -> str:
        """Get the current working directory."""
        return self.current_dir