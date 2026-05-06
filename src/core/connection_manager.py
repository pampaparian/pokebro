"""Connection manager with tiered fallback strategy"""

import asyncio
import logging
from typing import Tuple, Optional, List
from datetime import datetime

from src.core.config_manager import ConfigSettings
from src.core.auth_manager import AuthManager
from src.modes.ssh import SSHMode

logger = logging.getLogger(__name__)


class ConnectionManager:
    """Manages intelligent connection with tiered fallback"""
    
    def __init__(self, config: ConfigSettings, auth: AuthManager):
        """Initialize connection manager
        
        Args:
            config: Pokebro configuration
            auth: Authentication manager
        """
        self.config = config
        self.auth = auth
        self.connection_history: List[dict] = []
        self.active_mode: Optional[str] = None
        self.active_endpoint: Optional[str] = None
    
    async def connect(self) -> Tuple[str, str]:
        """Establish connection with automatic fallback
        
        Returns:
            Tuple of (mode, endpoint)
            
        Raises:
            ConnectionError: If all connection methods fail
        """
        # Determine connection order
        connection_order = self._get_connection_order()
        logger.info(f"Attempting connection in order: {connection_order}")
        
        last_error = None
        
        for mode in connection_order:
            try:
                logger.info(f"Attempting {mode} mode connection...")
                endpoint = await self._try_mode(mode)
                
                # Success
                self.active_mode = mode
                self.active_endpoint = endpoint
                self._record_connection_attempt(mode, True, None)
                logger.info(f"Successfully connected via {mode} mode at {endpoint}")
                return (mode, endpoint)
                
            except Exception as e:
                error_msg = str(e)
                logger.warning(f"Failed to connect via {mode}: {error_msg}")
                self._record_connection_attempt(mode, False, error_msg)
                last_error = e
                continue
        
        # All methods failed
        error_msg = f"All connection methods failed. Last error: {last_error}"
        logger.error(error_msg)
        raise ConnectionError(error_msg)
    
    async def _try_mode(self, mode: str) -> str:
        """Try to connect via specific mode
        
        Args:
            mode: Connection mode (gate, pc, ssh)
            
        Returns:
            Connection endpoint
            
        Raises:
            Exception: If connection fails
        """
        if mode == 'gate':
            return await self._try_gate()
        elif mode == 'pc':
            return await self._try_pc()
        elif mode == 'ssh':
            return await self._try_ssh()
        else:
            raise ValueError(f"Unknown connection mode: {mode}")
    
    async def _try_gate(self) -> str:
        """Try Gate mode connection (macOS)
        
        Returns:
            Connection endpoint
        """
        if not self.config.gate_enabled:
            raise ConnectionError("Gate mode is disabled in configuration")
        
        # TODO: Implement Gate mode
        raise NotImplementedError("Gate mode coming in Phase 2")
    
    async def _try_pc(self) -> str:
        """Try PC mode connection (Docker)
        
        Returns:
            Connection endpoint
        """
        if not self.config.pc_enabled:
            raise ConnectionError("PC mode is disabled in configuration")
        
        # TODO: Implement PC mode
        raise NotImplementedError("PC mode coming in Phase 2")
    
    async def _try_ssh(self) -> str:
        """Try SSH Bridge mode connection
        
        Returns:
            Connection endpoint
        """
        if not self.config.ssh_enabled:
            raise ConnectionError("SSH mode is disabled in configuration")
        
        ssh = SSHMode(self.config, self.auth)
        await ssh.connect()
        return f"{self.config.ssh_host}:{self.config.ssh_port}"
    
    def _get_connection_order(self) -> List[str]:
        """Get connection attempt order
        
        Returns:
            List of modes to try in order
        """
        # Disable specified modes
        disabled = set(self.config.disable_modes.split(',')) if self.config.disable_modes else set()
        
        # Default priority order
        priority_order = ['gate', 'pc', 'ssh']
        
        # Filter by enabled status and disabled list
        available_modes = []
        for mode in priority_order:
            if mode in disabled:
                continue
            if mode == 'gate' and not self.config.gate_enabled:
                continue
            if mode == 'pc' and not self.config.pc_enabled:
                continue
            if mode == 'ssh' and not self.config.ssh_enabled:
                continue
            available_modes.append(mode)
        
        # Specific mode requested
        if self.config.pokebro_mode != 'auto' and self.config.pokebro_mode in available_modes:
            return [self.config.pokebro_mode]
        
        # Auto mode with fallback
        return available_modes if available_modes else ['ssh']  # SSH as ultimate fallback
    
    def _record_connection_attempt(self, mode: str, success: bool, error: Optional[str] = None) -> None:
        """Record connection attempt in history
        
        Args:
            mode: Connection mode
            success: Whether connection was successful
            error: Error message if failed
        """
        self.connection_history.append({
            'timestamp': datetime.utcnow().isoformat(),
            'mode': mode,
            'success': success,
            'error': error
        })
    
    def get_connection_status(self) -> dict:
        """Get current connection status
        
        Returns:
            Connection status dictionary
        """
        return {
            'active': self.active_mode is not None,
            'mode': self.active_mode,
            'endpoint': self.active_endpoint,
            'history': self.connection_history
        }
