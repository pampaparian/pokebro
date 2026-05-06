"""Diagnostics engine for Pokebro"""

import asyncio
import logging
import socket
import sys
from pathlib import Path
from typing import List, Dict, Any

from src.core.config_manager import ConfigSettings

logger = logging.getLogger(__name__)


class DiagnosticsEngine:
    """Runs system diagnostics and provides actionable suggestions"""
    
    def __init__(self, config: ConfigSettings):
        """Initialize diagnostics engine
        
        Args:
            config: Pokebro configuration
        """
        self.config = config
        self.issues: List[Dict[str, Any]] = []
    
    async def run(self) -> List[Dict[str, Any]]:
        """Run all diagnostics checks
        
        Returns:
            List of detected issues with suggestions
        """
        self.issues = []
        
        # Core checks
        await self._check_python_version()
        await self._check_config_validity()
        
        # Mode-specific checks
        if self.config.pokebro_mode in ['gate', 'auto']:
            await self._check_gate_mode()
        
        if self.config.pokebro_mode in ['pc', 'auto']:
            await self._check_pc_mode()
        
        if self.config.pokebro_mode in ['ssh', 'auto']:
            await self._check_ssh_mode()
        
        return self.issues
    
    async def _check_python_version(self) -> None:
        """Check Python version compatibility"""
        version = sys.version_info
        if version.major < 3 or (version.major == 3 and version.minor < 10):
            self.issues.append({
                'severity': 'critical',
                'mode': 'core',
                'problem': f"Python {version.major}.{version.minor} detected (need 3.10+)",
                'suggestion': "Install Python 3.10 or newer: https://www.python.org/downloads/"
            })
    
    async def _check_config_validity(self) -> None:
        """Check configuration validity"""
        if not self.config.poke_api_key or self.config.poke_api_key == "your-jwt-token-here":
            self.issues.append({
                'severity': 'critical',
                'mode': 'config',
                'problem': "POKE_API_KEY is not configured",
                'suggestion': "Edit .env file and set POKE_API_KEY to your JWT token"
            })
    
    async def _check_gate_mode(self) -> None:
        """Check Gate mode prerequisites"""
        # Gate is macOS only
        if sys.platform != 'darwin':
            self.issues.append({
                'severity': 'warning',
                'mode': 'gate',
                'problem': "Gate mode requires macOS (your OS is not supported)",
                'suggestion': "Use PC mode (Docker) or SSH mode instead"
            })
    
    async def _check_pc_mode(self) -> None:
        """Check PC mode prerequisites (Docker)"""
        # Try to detect Docker
        try:
            result = await asyncio.create_subprocess_exec(
                'docker', '--version',
                stdout=asyncio.subprocess.PIPE,
                stderr=asyncio.subprocess.PIPE
            )
            await result.wait()
            if result.returncode != 0:
                raise Exception("Docker not running")
        except (FileNotFoundError, Exception):
            self.issues.append({
                'severity': 'warning',
                'mode': 'pc',
                'problem': "Docker is not installed or not running",
                'suggestion': "Install Docker or start Docker daemon: https://docs.docker.com/get-docker/"
            })
    
    async def _check_ssh_mode(self) -> None:
        """Check SSH mode prerequisites"""
        # Check SSH configuration
        if not self.config.ssh_host:
            self.issues.append({
                'severity': 'error',
                'mode': 'ssh',
                'problem': "SSH_HOST is not configured",
                'suggestion': "Set SSH_HOST in .env file"
            })
        
        if not self.config.ssh_user:
            self.issues.append({
                'severity': 'error',
                'mode': 'ssh',
                'problem': "SSH_USER is not configured",
                'suggestion': "Set SSH_USER in .env file"
            })
        
        if not self.config.ssh_password and not self.config.ssh_key_path:
            self.issues.append({
                'severity': 'error',
                'mode': 'ssh',
                'problem': "No SSH authentication method configured",
                'suggestion': "Set either SSH_PASSWORD or SSH_KEY_PATH in .env file"
            })
        
        # Check SSH key if specified
        if self.config.ssh_key_path:
            key_path = Path(self.config.ssh_key_path)
            if not key_path.exists():
                self.issues.append({
                    'severity': 'error',
                    'mode': 'ssh',
                    'problem': f"SSH key not found: {self.config.ssh_key_path}",
                    'suggestion': f"Verify SSH_KEY_PATH exists. Try: ls -la {self.config.ssh_key_path}"
                })
            else:
                # Check key permissions (should be 600)
                mode = key_path.stat().st_mode & 0o777
                if mode != 0o600:
                    self.issues.append({
                        'severity': 'warning',
                        'mode': 'ssh',
                        'problem': f"SSH key permissions are {oct(mode)} (should be 0600)",
                        'suggestion': f"Fix permissions: chmod 600 {self.config.ssh_key_path}"
                    })
        
        # Test SSH connectivity
        try:
            sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            sock.settimeout(3)
            result = sock.connect_ex((self.config.ssh_host, self.config.ssh_port))
            sock.close()
            
            if result != 0:
                self.issues.append({
                    'severity': 'warning',
                    'mode': 'ssh',
                    'problem': f"Cannot reach SSH server at {self.config.ssh_host}:{self.config.ssh_port}",
                    'suggestion': f"Verify SSH server is running and accessible. Check: ssh -v {self.config.ssh_user}@{self.config.ssh_host}"
                })
        except Exception as e:
            self.issues.append({
                'severity': 'error',
                'mode': 'ssh',
                'problem': f"SSH connectivity test failed: {str(e)}",
                'suggestion': "Check network connectivity and SSH server availability"
            })
