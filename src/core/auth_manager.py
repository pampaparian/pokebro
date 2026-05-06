"""Authentication management for Pokebro"""

import json
import base64
from typing import Optional, Dict, Any
from datetime import datetime
import logging

logger = logging.getLogger(__name__)


class AuthManager:
    """Manages JWT authentication - single source of truth"""
    
    def __init__(self, poke_api_key: str):
        """Initialize authentication manager
        
        Args:
            poke_api_key: JWT token for Poke API
        """
        if not poke_api_key or not poke_api_key.strip():
            raise ValueError("POKE_API_KEY cannot be empty")
        
        self.poke_api_key = poke_api_key
        self._payload: Optional[Dict[str, Any]] = None
    
    def validate_token(self) -> bool:
        """Validate JWT token format and expiry
        
        Returns:
            True if token is valid, False otherwise
        """
        try:
            # Basic JWT structure validation (header.payload.signature)
            parts = self.poke_api_key.split('.')
            if len(parts) != 3:
                logger.error("Invalid JWT format: expected 3 parts")
                return False
            
            # Decode payload (part 2)
            payload_part = parts[1]
            # Add padding if needed
            padding = 4 - len(payload_part) % 4
            if padding != 4:
                payload_part += '=' * padding
            
            try:
                payload_json = base64.urlsafe_b64decode(payload_part)
                self._payload = json.loads(payload_json)
            except Exception as e:
                logger.error(f"Failed to decode JWT payload: {str(e)}")
                return False
            
            # Check expiry if present
            if 'exp' in self._payload:
                exp_timestamp = self._payload['exp']
                current_timestamp = datetime.utcnow().timestamp()
                if current_timestamp > exp_timestamp:
                    logger.error(f"JWT token expired at {datetime.fromtimestamp(exp_timestamp)}")
                    return False
            
            logger.info("JWT token validated successfully")
            return True
            
        except Exception as e:
            logger.error(f"Token validation error: {str(e)}")
            return False
    
    def get_auth_header(self) -> Dict[str, str]:
        """Get authorization header for API requests
        
        Returns:
            Dictionary with Authorization header
        """
        return {
            "Authorization": f"Bearer {self.poke_api_key}",
            "Content-Type": "application/json"
        }
    
    def get_masked_key(self) -> str:
        """Get masked API key for logging (security)
        
        Returns:
            Masked key showing only first and last 4 characters
        """
        if len(self.poke_api_key) <= 8:
            return "****"
        return f"{self.poke_api_key[:4]}...{self.poke_api_key[-4:]}"
    
    def get_payload(self) -> Optional[Dict[str, Any]]:
        """Get decoded JWT payload (after validation)
        
        Returns:
            Payload dictionary or None if not validated
        """
        if self._payload is None:
            if not self.validate_token():
                return None
        return self._payload
    
    def is_expired(self) -> bool:
        """Check if token is expired
        
        Returns:
            True if expired, False if valid
        """
        payload = self.get_payload()
        if not payload or 'exp' not in payload:
            return False
        
        exp_timestamp = payload['exp']
        current_timestamp = datetime.utcnow().timestamp()
        return current_timestamp > exp_timestamp
    
    def get_time_to_expiry(self) -> Optional[int]:
        """Get seconds until token expiry
        
        Returns:
            Seconds until expiry, or None if no expiry or not validated
        """
        payload = self.get_payload()
        if not payload or 'exp' not in payload:
            return None
        
        exp_timestamp = payload['exp']
        current_timestamp = datetime.utcnow().timestamp()
        return max(0, int(exp_timestamp - current_timestamp))
