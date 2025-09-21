# pyterm/core/system_monitor.py
import psutil
import time
from typing import Dict, Any

class SystemMonitor:
    """Monitor system resources."""
    
    def __init__(self):
        self.metrics_history = {
            'cpu': [],
            'memory': [],
            'disk': [],
            'network': []
        }
        self.max_history = 100
    
    def get_system_status(self) -> Dict[str, Any]:
        """Get current system status."""
        cpu_percent = psutil.cpu_percent(interval=0.1)
        memory = psutil.virtual_memory()
        disk = psutil.disk_usage('/')
        network = psutil.net_io_counters()
        
        status = {
            'cpu': {
                'percent': cpu_percent,
                'cores': psutil.cpu_count(),
                'frequency': psutil.cpu_freq().current if psutil.cpu_freq() else 0
            },
            'memory': {
                'total': memory.total,
                'available': memory.available,
                'used': memory.used,
                'percent': memory.percent
            },
            'disk': {
                'total': disk.total,
                'used': disk.used,
                'free': disk.free,
                'percent': disk.percent
            },
            'network': {
                'bytes_sent': network.bytes_sent,
                'bytes_recv': network.bytes_recv,
                'packets_sent': network.packets_sent,
                'packets_recv': network.packets_recv
            },
            'timestamp': time.time()
        }
        
        # Update history
        self._update_history(status)
        
        return status
    
    def _update_history(self, status: Dict[str, Any]) -> None:
        """Update metrics history."""
        for metric in self.metrics_history.keys():
            if metric in status:
                self.metrics_history[metric].append(status[metric])
                # Trim history if needed
                if len(self.metrics_history[metric]) > self.max_history:
                    self.metrics_history[metric].pop(0)
    
    def get_history(self, metric: str, limit: int = 10) -> list:
        """Get history for a specific metric."""
        if metric not in self.metrics_history:
            return []
        
        return self.metrics_history[metric][-limit:]
    
    def get_process_details(self, pid: int) -> Dict[str, Any]:
        """Get detailed information about a process."""
        try:
            process = psutil.Process(pid)
            with process.oneshot():
                info = {
                    'pid': pid,
                    'name': process.name(),
                    'status': process.status(),
                    'cpu_percent': process.cpu_percent(),
                    'memory_percent': process.memory_percent(),
                    'memory_info': process.memory_info()._asdict(),
                    'create_time': process.create_time(),
                    'threads': process.num_threads(),
                    'open_files': len(process.open_files()),
                    'connections': len(process.connections())
                }
            return info
        except psutil.NoSuchProcess:
            return {'error': f'Process {pid} does not exist'}
        except psutil.AccessDenied:
            return {'error': f'Access denied to process {pid}'}