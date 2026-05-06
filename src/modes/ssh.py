"""SSH Bridge mode implementation"""

import asyncio
import logging
from pathlib import Path
from typing import Optional, Dict, Any

import paramiko
from paramiko import SSHClient, AutoAddPolicy, RSAKey
from paramiko.ssh_exception import SSHException, AuthenticationException

from src.core.config_manager import ConfigSettings
from src.core.auth_manager import AuthManager

logger = logging.getLogger(__name__)


class SSHMode:
    """SSH Bridge mode for remote server access"""
    
    def __init__(self, config: ConfigSettings, auth: AuthManager):
        """Initialize SSH mode
        
        Args:
            config: Pokebro configuration
            auth: Authentication manager
        """
        self.config = config
        self.auth = auth
        self.client: Optional[SSHClient] = None
        self.connected = False
    
    async def connect(self) -> None:
        """Establish SSH connection
        
        Raises:
            ConnectionError: If SSH connection fails
        """
        try:
            # Create SSH client
            self.client = SSHClient()
            self.client.set_missing_host_key_policy(AutoAddPolicy())
            
            logger.info(f"Connecting to SSH server {self.config.ssh_host}:{self.config.ssh_port}...")
            
            # Prepare authentication
            if self.config.ssh_key_path:
                await self._connect_with_key()
            elif self.config.ssh_password:
                await self._connect_with_password()
            else:
                raise ValueError("No SSH authentication method configured")
            
            self.connected = True
            logger.info(f"SSH connection established to {self.config.ssh_host}")
            
        except AuthenticationException as e:
            error = f"SSH authentication failed: {str(e)}"
            logger.error(error)
            raise ConnectionError(error)
        except SSHException as e:
            error = f"SSH error: {str(e)}"
            logger.error(error)
            raise ConnectionError(error)
        except Exception as e:
            error = f"SSH connection failed: {str(e)}"
            logger.error(error)
            raise ConnectionError(error)
    
    async def _connect_with_key(self) -> None:
        """Connect to SSH server using private key
        
        Raises:
            FileNotFoundError: If key file doesn't exist
            Exception: If connection fails
        """
        key_path = Path(self.config.ssh_key_path)
        
        if not key_path.exists():
            raise FileNotFoundError(f"SSH key not found: {self.config.ssh_key_path}")
        
        # Load private key
        try:
            pkey = RSAKey.from_private_key_file(
                str(key_path),
                password=self.config.ssh_key_passphrase
            )
        except Exception as e:
            raise ValueError(f"Failed to load SSH key: {str(e)}")
        
        # Connect with key
        self.client.connect(
            hostname=self.config.ssh_host,
            port=self.config.ssh_port,
            username=self.config.ssh_user,
            pkey=pkey,
            timeout=self.config.ssh_connect_timeout,
            allow_agent=True,
            look_for_keys=True
        )
    
    async def _connect_with_password(self) -> None:
        """Connect to SSH server using password
        
        Raises:
            Exception: If connection fails
        """
        self.client.connect(
            hostname=self.config.ssh_host,
            port=self.config.ssh_port,
            username=self.config.ssh_user,
            password=self.config.ssh_password,
            timeout=self.config.ssh_connect_timeout,
            allow_agent=False,
            look_for_keys=False
        )
    
    async def execute(self, command: str) -> Dict[str, Any]:
        """Execute command on remote server
        
        Args:
            command: Shell command to execute
            
        Returns:
            Dictionary with stdout, stderr, and return code
            
        Raises:
            RuntimeError: If not connected
        """
        if not self.connected or not self.client:
            raise RuntimeError("SSH connection not established")
        
        try:
            logger.debug(f"Executing remote command: {command}")
            
            stdin, stdout, stderr = self.client.exec_command(
                command,
                timeout=self.config.ssh_command_timeout
            )
            
            output = stdout.read().decode('utf-8')
            error = stderr.read().decode('utf-8')
            return_code = stdout.channel.recv_exit_status()
            
            result = {
                'command': command,
                'stdout': output,
                'stderr': error,
                'return_code': return_code,
                'success': return_code == 0
            }
            
            logger.debug(f"Command result: {result}")
            return result
            
        except Exception as e:
            logger.error(f"Command execution failed: {str(e)}")
            raise
    
    async def get_server_info(self) -> Dict[str, Any]:
        """Get basic information about remote server
        
        Returns:
            Dictionary with server information
            
        Raises:
            RuntimeError: If not connected
        """
        if not self.connected:
            raise RuntimeError("SSH connection not established")
        
        try:
            info = {}
            
            # Hostname
            result = await self.execute("hostname")
            info['hostname'] = result['stdout'].strip()
            
            # OS info
            result = await self.execute("uname -s")
            info['os'] = result['stdout'].strip()
            
            # Kernel
            result = await self.execute("uname -r")
            info['kernel'] = result['stdout'].strip()
            
            # Uptime
            result = await self.execute("uptime")
            info['uptime'] = result['stdout'].strip()
            
            # Disk usage
            result = await self.execute("df -h /")
            info['disk_usage'] = result['stdout'].strip()
            
            # Memory
            result = await self.execute("free -h")
            info['memory'] = result['stdout'].strip()
            
            logger.info(f"Retrieved server info from {self.config.ssh_host}")
            return info
            
        except Exception as e:
            logger.error(f"Failed to retrieve server info: {str(e)}")
            raise
    
    async def disconnect(self) -> None:
        """Close SSH connection"""
        if self.client:
            try:
                self.client.close()
                self.connected = False
                logger.info("SSH connection closed")
            except Exception as e:
                logger.error(f"Error closing SSH connection: {str(e)}")
    
    def __del__(self):
        """Cleanup on object destruction"""
        if self.connected and self.client:
            try:
                self.client.close()
            except Exception:
                pass
