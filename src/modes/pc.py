"""PC mode implementation (Phase 2)"""

import logging
from src.core.config_manager import ConfigSettings
from src.core.auth_manager import AuthManager

logger = logging.getLogger(__name__)


class PCMode:
    """PC mode for Docker/containerized environment - Coming in Phase 2
    
    This mode enables Poke to access your system via a Docker sandbox:
    - Execute commands in isolated environment
    - Manage interactive terminal sessions
    - Mount volumes for file access
    - Secure sandbox isolation
    """
    
    def __init__(self, config: ConfigSettings, auth: AuthManager):
        """Initialize PC mode
        
        Args:
            config: Pokebro configuration
            auth: Authentication manager
        """
        self.config = config
        self.auth = auth
        self.connected = False
    
    async def connect(self) -> None:
        """Establish PC connection (Phase 2)"""
        raise NotImplementedError("PC mode is coming in Phase 2")
