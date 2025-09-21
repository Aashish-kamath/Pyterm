# pyterm/plugins/network_tools.py
import socket
import requests
import subprocess
import platform
from typing import Dict, List, Any

class NetworkTools:
    """Network-related commands and utilities."""
    
    def __init__(self):
        self.command_handlers = {
            'ping': self._handle_ping,
            'ifconfig': self._handle_ifconfig,
            'netstat': self._handle_netstat,
            'curl': self._handle_curl,
            'wget': self._handle_wget,
            'nslookup': self._handle_nslookup,
            'dig': self._handle_dig,
            'traceroute': self._handle_traceroute,
        }
    
    def get_handlers(self) -> Dict[str, Any]:
        """Return all command handlers."""
        return self.command_handlers
    
    def _handle_ping(self, args: List[str]) -> Dict[str, Any]:
        """Ping a host."""
        if not args:
            return {
                "success": False,
                "output": "ping: missing host operand",
                "error": True
            }
        
        host = args[0]
        count = '4'  # Default count
        if len(args) > 1 and args[1].isdigit():
            count = args[1]
        
        try:
            # Platform-specific ping command
            if platform.system().lower() == "windows":
                cmd = ["ping", "-n", count, host]
            else:
                cmd = ["ping", "-c", count, host]
            
            result = subprocess.run(
                cmd, 
                capture_output=True, 
                text=True, 
                timeout=30
            )
            
            return {
                "success": True,
                "output": result.stdout if result.returncode == 0 else result.stderr,
                "error": result.returncode != 0
            }
            
        except subprocess.TimeoutExpired:
            return {
                "success": False,
                "output": f"ping: timeout waiting for {host}",
                "error": True
            }
        except Exception as e:
            return {
                "success": False,
                "output": f"ping: error pinging {host}: {str(e)}",
                "error": True
            }
    
    def _handle_ifconfig(self, args: List[str]) -> Dict[str, Any]:
        """Show network interface configuration."""
        try:
            if platform.system().lower() == "windows":
                cmd = ["ipconfig", "/all"]
            else:
                cmd = ["ifconfig", "-a"]
            
            result = subprocess.run(cmd, capture_output=True, text=True)
            
            return {
                "success": True,
                "output": result.stdout if result.returncode == 0 else result.stderr,
                "error": result.returncode != 0
            }
            
        except Exception as e:
            return {
                "success": False,
                "output": f"ifconfig: error: {str(e)}",
                "error": True
            }
    
    def _handle_netstat(self, args: List[str]) -> Dict[str, Any]:
        """Show network statistics."""
        try:
            if platform.system().lower() == "windows":
                cmd = ["netstat", "-ano"]
            else:
                cmd = ["netstat", "-tulpn"]
            
            result = subprocess.run(cmd, capture_output=True, text=True)
            
            return {
                "success": True,
                "output": result.stdout if result.returncode == 0 else result.stderr,
                "error": result.returncode != 0
            }
            
        except Exception as e:
            return {
                "success": False,
                "output": f"netstat: error: {str(e)}",
                "error": True
            }
    
    def _handle_curl(self, args: List[str]) -> Dict[str, Any]:
        """Transfer data from or to a server."""
        if not args:
            return {
                "success": False,
                "output": "curl: missing URL operand",
                "error": True
            }
        
        url = args[0]
        method = "GET"
        headers = {}
        data = None
        
        # Parse additional arguments
        for i, arg in enumerate(args[1:]):
            if arg == "-X" and i + 2 < len(args):
                method = args[i + 2]
            elif arg == "-H" and i + 2 < len(args):
                header = args[i + 2].split(":", 1)
                if len(header) == 2:
                    headers[header[0].strip()] = header[1].strip()
            elif arg == "-d" and i + 2 < len(args):
                data = args[i + 2]
        
        try:
            response = requests.request(
                method=method,
                url=url,
                headers=headers,
                data=data,
                timeout=30
            )
            
            result = {
                "status_code": response.status_code,
                "headers": dict(response.headers),
                "content": response.text,
                "url": response.url
            }
            
            return {
                "success": True,
                "output": result,
                "error": False
            }
            
        except requests.exceptions.RequestException as e:
            return {
                "success": False,
                "output": f"curl: error: {str(e)}",
                "error": True
            }
    
    def _handle_wget(self, args: List[str]) -> Dict[str, Any]:
        """Retrieve files from the web."""
        if not args:
            return {
                "success": False,
                "output": "wget: missing URL operand",
                "error": True
            }
        
        url = args[0]
        
        try:
            response = requests.get(url, timeout=30)
            
            # Extract filename from URL or headers
            filename = url.split("/")[-1]
            if "content-disposition" in response.headers:
                content_disposition = response.headers["content-disposition"]
                if "filename=" in content_disposition:
                    filename = content_disposition.split("filename=")[1].strip('"')
            
            # Save file
            with open(filename, "wb") as f:
                f.write(response.content)
            
            return {
                "success": True,
                "output": f"Downloaded '{filename}' from {url}",
                "error": False
            }
            
        except requests.exceptions.RequestException as e:
            return {
                "success": False,
                "output": f"wget: error: {str(e)}",
                "error": True
            }
        except IOError as e:
            return {
                "success": False,
                "output": f"wget: error writing file: {str(e)}",
                "error": True
            }
    
    def _handle_nslookup(self, args: List[str]) -> Dict[str, Any]:
        """Query Internet name servers."""
        if not args:
            return {
                "success": False,
                "output": "nslookup: missing host operand",
                "error": True
            }
        
        host = args[0]
        
        try:
            # Try to resolve hostname
            ip_address = socket.gethostbyname(host)
            
            # Try reverse lookup
            try:
                hostname = socket.gethostbyaddr(ip_address)[0]
            except socket.herror:
                hostname = "Unknown"
            
            result = {
                "host": host,
                "ip_address": ip_address,
                "hostname": hostname
            }
            
            return {
                "success": True,
                "output": result,
                "error": False
            }
            
        except socket.gaierror:
            return {
                "success": False,
                "output": f"nslookup: unable to resolve {host}",
                "error": True
            }
        except Exception as e:
            return {
                "success": False,
                "output": f"nslookup: error: {str(e)}",
                "error": True
            }
    
    def _handle_dig(self, args: List[str]) -> Dict[str, Any]:
        """DNS lookup utility."""
        if not args:
            return {
                "success": False,
                "output": "dig: missing domain operand",
                "error": True
            }
        
        domain = args[0]
        record_type = "A"
        if len(args) > 1:
            record_type = args[1].upper()
        
        try:
            # For a proper implementation, we'd use a DNS library
            # This is a simplified version
            if record_type == "A":
                ip_address = socket.gethostbyname(domain)
                result = {
                    "domain": domain,
                    "record_type": record_type,
                    "answer": ip_address
                }
            else:
                # For other record types, we'd need proper DNS resolution
                result = {
                    "domain": domain,
                    "record_type": record_type,
                    "answer": f"Record type {record_type} not implemented in this simplified version"
                }
            
            return {
                "success": True,
                "output": result,
                "error": False
            }
            
        except socket.gaierror:
            return {
                "success": False,
                "output": f"dig: unable to resolve {domain}",
                "error": True
            }
        except Exception as e:
            return {
                "success": False,
                "output": f"dig: error: {str(e)}",
                "error": True
            }
    
    def _handle_traceroute(self, args: List[str]) -> Dict[str, Any]:
        """Print the route packets take to network host."""
        if not args:
            return {
                "success": False,
                "output": "traceroute: missing host operand",
                "error": True
            }
        
        host = args[0]
        
        try:
            if platform.system().lower() == "windows":
                cmd = ["tracert", host]
            else:
                cmd = ["traceroute", host]
            
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=60)
            
            return {
                "success": True,
                "output": result.stdout if result.returncode == 0 else result.stderr,
                "error": result.returncode != 0
            }
            
        except subprocess.TimeoutExpired:
            return {
                "success": False,
                "output": f"traceroute: timeout waiting for {host}",
                "error": True
            }
        except Exception as e:
            return {
                "success": False,
                "output": f"traceroute: error: {str(e)}",
                "error": True
            }
# Add this to pyterm/plugins/network_tools.py
    def get_public_ip(self) -> Dict[str, Any]:
        """Get public IP information."""
        try:
            response = requests.get('https://httpbin.org/ip', timeout=10)
            ip_data = response.json()
            
            # Get more details from ipapi
            try:
                details_response = requests.get(f'https://ipapi.co/{ip_data["origin"]}/json/', timeout=10)
                details = details_response.json()
            except:
                details = {"error": "Could not fetch details"}
            
            return {
                "success": True,
                "output": {
                    "ip": ip_data["origin"],
                    "details": details
                },
                "error": False
            }
            
        except Exception as e:
            return {
                "success": False,
                "output": f"Error getting public IP: {str(e)}",
                "error": True
            }