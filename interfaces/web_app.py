#!/usr/bin/env python3
"""
PyTerm Web Interface with Command Execution
A web-based terminal that can execute real system commands
"""

import os
import subprocess
import json
import platform
from flask import Flask, render_template, request, jsonify
import psutil
from datetime import datetime

app = Flask(__name__)

# Global state to maintain current directory per session
current_directory = os.path.expanduser("~")

@app.route('/')
def index():
    """Main terminal interface"""
    global current_directory
    
    # Pass template variables to the HTML file
    template_vars = {
        'platform_info': f"{platform.system()} {platform.release()}",
        'current_time': datetime.now().strftime("%H:%M:%S"),
        'system_info': f"{platform.platform()}",
        'python_version': platform.python_version(),
        'current_dir': current_directory,
        'prompt': get_prompt()
    }
    
    return render_template('terminal.html', **template_vars)

@app.route('/execute', methods=['POST'])
def execute_command():
    """Execute a command and return the result"""
    global current_directory
    
    try:
        data = request.get_json()
        command = data.get('command', '').strip()
        
        if not command:
            return jsonify({'success': False, 'error': 'No command provided'})
        
        # Handle directory changes specially
        if command.startswith('cd ') or command == 'cd':
            return handle_cd_command(command)
        
        # Execute the command
        result = run_command(command, current_directory)
        
        return jsonify({
            'success': True,
            'output': result['output'],
            'error': result['error'],
            'cwd': current_directory
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': f'Server error: {str(e)}'
        })

@app.route('/sysinfo')
def system_info():
    """Get detailed system information"""
    try:
        info = {
            'platform': platform.platform(),
            'system': platform.system(),
            'release': platform.release(),
            'version': platform.version(),
            'machine': platform.machine(),
            'processor': platform.processor(),
            'python_version': platform.python_version(),
            'current_directory': current_directory,
            'cpu_count': psutil.cpu_count(),
            'cpu_percent': psutil.cpu_percent(interval=1),
            'memory': {
                'total': psutil.virtual_memory().total,
                'available': psutil.virtual_memory().available,
                'percent': psutil.virtual_memory().percent
            },
            'disk_usage': {
                'total': psutil.disk_usage('/').total if os.name != 'nt' else psutil.disk_usage('C:').total,
                'free': psutil.disk_usage('/').free if os.name != 'nt' else psutil.disk_usage('C:').free,
                'percent': psutil.disk_usage('/').percent if os.name != 'nt' else psutil.disk_usage('C:').percent
            }
        }
        return jsonify(info)
    except Exception as e:
        return jsonify({'error': str(e)})

def handle_cd_command(command):
    """Handle directory change commands"""
    global current_directory
    
    try:
        if command == 'cd':
            # cd with no arguments goes to home
            new_dir = os.path.expanduser("~")
        else:
            # cd with path
            path = command[3:].strip()
            if path.startswith('~'):
                path = os.path.expanduser(path)
            elif not os.path.isabs(path):
                path = os.path.join(current_directory, path)
            new_dir = os.path.abspath(path)
        
        if os.path.exists(new_dir) and os.path.isdir(new_dir):
            current_directory = new_dir
            return jsonify({
                'success': True,
                'output': f'Changed directory to: {current_directory}',
                'cwd': current_directory
            })
        else:
            return jsonify({
                'success': False,
                'error': f'Directory not found: {new_dir}'
            })
    
    except Exception as e:
        return jsonify({
            'success': False,
            'error': f'cd error: {str(e)}'
        })

def run_command(command, cwd):
    """Execute a system command and return the result"""
    try:
        # Security: Basic command filtering (expand this for production)
        dangerous_commands = ['rm -rf /', 'del /f /q C:\\*', 'format', 'fdisk']
        if any(danger in command.lower() for danger in dangerous_commands):
            return {
                'output': '',
                'error': 'Command blocked for security reasons'
            }
        
        # Execute command
        process = subprocess.Popen(
            command,
            shell=True,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            cwd=cwd
        )
        
        stdout, stderr = process.communicate(timeout=30)  # 30 second timeout
        
        output = stdout if stdout else ''
        error = stderr if stderr and process.returncode != 0 else ''
        
        return {
            'output': output.strip(),
            'error': error.strip()
        }
        
    except subprocess.TimeoutExpired:
        return {
            'output': '',
            'error': 'Command timed out (30 seconds limit)'
        }
    except Exception as e:
        return {
            'output': '',
            'error': f'Execution error: {str(e)}'
        }

def get_prompt():
    """Generate the terminal prompt"""
    try:
        username = os.getenv('USER') or os.getenv('USERNAME') or 'user'
        hostname = platform.node()
        short_path = current_directory.replace(os.path.expanduser("~"), "~")
        if len(short_path) > 30:
            short_path = "..." + short_path[-27:]
        return f"{username}@{hostname}:{short_path}"
    except:
        return "$"

if __name__ == "__main__":
    print("Starting PyTerm Web Terminal...")
    print(f"Platform: {platform.platform()}")
    print(f"Python: {platform.python_version()}")
    print(f"Current Directory: {current_directory}")
    print("Open your browser to: http://localhost:5000")
    print("Press Ctrl+C to stop")
    
    app.run(debug=True, host='0.0.0.0', port=5000)