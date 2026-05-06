#!/usr/bin/env python3
"""Pokebro - Main entry point"""

import asyncio
import sys
from pathlib import Path

from src.core.config_manager import ConfigManager
from src.core.auth_manager import AuthManager
from src.core.diagnostics import DiagnosticsEngine
from src.core.connection_manager import ConnectionManager
from src.modes.ssh import SSHMode


async def main():
    """Main Pokebro entry point"""
    print("\n🌉 Pokebro - Unified Poke Bridge v0.1.0\n")
    
    try:
        # 1. Load configuration
        print("[1/4] Loading configuration...")
        config = ConfigManager.load()
        print(f"✓ Config loaded. Mode: {config.pokebro_mode}")
        
        # 2. Validate authentication
        print("[2/4] Validating authentication...")
        auth = AuthManager(config.poke_api_key)
        if not auth.validate_token():
            print("✗ Authentication failed. Invalid POKE_API_KEY.")
            sys.exit(1)
        print("✓ Authentication valid")
        
        # 3. Run diagnostics
        if config.diagnostics_enabled:
            print("[3/4] Running diagnostics...")
            diagnostics = DiagnosticsEngine(config)
            issues = await diagnostics.run()
            if issues:
                print(f"⚠ Found {len(issues)} issue(s):")
                for issue in issues:
                    print(f"  - {issue['problem']}")
                    print(f"    Fix: {issue['suggestion']}")
            else:
                print("✓ All systems nominal")
        else:
            print("[3/4] Diagnostics skipped")
        
        # 4. Establish connection
        print("[4/4] Establishing connection...")
        connection_mgr = ConnectionManager(config, auth)
        mode, endpoint = await connection_mgr.connect()
        print(f"✓ Connected via {mode.upper()} mode at {endpoint}")
        
        # 5. Start server
        print(f"\n✓ Pokebro is running on {config.pokebro_host}:{config.pokebro_port}")
        print("  Press Ctrl+C to stop\n")
        
        # Keep running
        while True:
            await asyncio.sleep(1)
            
    except KeyboardInterrupt:
        print("\n\n✓ Pokebro stopped")
        sys.exit(0)
    except Exception as e:
        print(f"\n✗ Error: {str(e)}")
        sys.exit(1)


if __name__ == "__main__":
    asyncio.run(main())
