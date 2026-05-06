"""Unified configuration management for Pokebro"""

import os
from pathlib import Path
from typing import Optional
from pydantic import Field, validator
from pydantic_settings import BaseSettings


class ConfigSettings(BaseSettings):
    """Pokebro configuration - single source of truth"""
    
    # ===== Authentication =====
    poke_api_key: str = Field(..., description="JWT token for Poke API")
    
    # ===== Core Settings =====
    pokebro_mode: str = Field(default="auto", description="Connection mode: auto, gate, pc, ssh")
    pokebro_host: str = Field(default="0.0.0.0", description="Server host")
    pokebro_port: int = Field(default=8888, description="Server port")
    
    # ===== Gate Mode =====
    gate_enabled: bool = Field(default=True)
    gate_tunnel_enabled: bool = Field(default=False)
    gate_tunnel_provider: str = Field(default="cloudflare")
    
    # ===== PC Mode =====
    pc_enabled: bool = Field(default=True)
    pc_docker_image: str = Field(default="poke-pc:latest")
    pc_container_name: str = Field(default="pokebro-pc")
    pc_volume_path: Optional[str] = Field(default=None)
    
    # ===== SSH Mode =====
    ssh_enabled: bool = Field(default=True)
    ssh_host: str = Field(default="localhost")
    ssh_port: int = Field(default=22)
    ssh_user: str = Field(default="")
    ssh_password: Optional[str] = Field(default=None)
    ssh_key_path: Optional[str] = Field(default=None)
    ssh_key_passphrase: Optional[str] = Field(default=None)
    ssh_connect_timeout: int = Field(default=10)
    ssh_command_timeout: int = Field(default=30)
    
    # ===== Diagnostics & Logging =====
    log_level: str = Field(default="INFO")
    diagnostics_enabled: bool = Field(default=True)
    auto_fix_suggestions: bool = Field(default=True)
    log_file: Optional[str] = Field(default=None)
    
    # ===== Advanced =====
    retry_max_attempts: int = Field(default=3)
    retry_backoff_factor: float = Field(default=2.0)
    disable_modes: str = Field(default="")
    
    @validator('pokebro_mode')
    def validate_mode(cls, v):
        """Validate connection mode"""
        valid_modes = ['auto', 'gate', 'pc', 'ssh']
        if v not in valid_modes:
            raise ValueError(f"Invalid mode '{v}'. Must be one of: {', '.join(valid_modes)}")
        return v.lower()
    
    @validator('ssh_connect_timeout', 'ssh_command_timeout')
    def validate_timeouts(cls, v):
        """Validate timeout values"""
        if v <= 0:
            raise ValueError("Timeouts must be positive integers")
        return v
    
    class Config:
        env_file = '.env'
        env_file_encoding = 'utf-8'
        case_sensitive = False


class ConfigManager:
    """Manages unified Pokebro configuration"""
    
    _instance: Optional[ConfigSettings] = None
    
    @classmethod
    def load(cls) -> ConfigSettings:
        """Load and validate configuration"""
        if cls._instance is None:
            # Check for .env file
            env_path = Path('.env')
            if not env_path.exists():
                raise FileNotFoundError(
                    "Configuration file '.env' not found.\n"
                    "Please copy .env.example to .env and configure your settings."
                )
            
            try:
                cls._instance = ConfigSettings()
            except Exception as e:
                raise ValueError(f"Configuration validation failed: {str(e)}")
        
        return cls._instance
    
    @classmethod
    def validate(cls) -> bool:
        """Validate configuration without loading full settings"""
        try:
            cls.load()
            return True
        except Exception:
            return False
    
    @classmethod
    def get(cls, key: str, default=None):
        """Get a configuration value"""
        config = cls.load()
        return getattr(config, key, default)
