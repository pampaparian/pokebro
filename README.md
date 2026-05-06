# Pokebro 🌉

**Pokebro** ("bro" = bridge in Swedish) is a unified, user-friendly Poke connection tool that replaces fragmented solutions. It intelligently bridges Poke/AI agents to your infrastructure—whether local, containerized, or remote—with zero friction.

## Why Pokebro?

Poke integrations were previously fragmented across three separate tools:
- **poke-gate** - macOS local bridge
- **poke-pc** - Docker/containerized PC bridge
- **poke-ssh-bridge-mcp** - Remote SSH bridge

**Pokebro unifies them** into a single, intelligent tool that:
- ✅ Auto-detects your environment
- ✅ Automatically falls back through connection tiers (Gate → PC → SSH)
- ✅ Uses a single `POKE_API_KEY` (JWT) as the source of truth
- ✅ Provides a beautiful TUI (like OpenCode) + optional web dashboard
- ✅ Shows crystal-clear diagnostics when things go wrong
- ✅ Suggests exactly how to fix issues

## Features

### 🔐 Single Authentication
- One `POKE_API_KEY` (JWT) for all connection modes
- Secure token validation and masked logging
- No credential duplication

### 🔄 Intelligent Connection Fallback
Automatically tries connection modes in priority order:
1. **Native/Gate Mode** - Direct local access (macOS)
2. **PC/Docker Mode** - Containerized environment (Linux/macOS/Windows)
3. **SSH Bridge** - Remote server fallback (ultimate fail-safe)

If any connection fails (401, port closed, timeout), Pokebro automatically switches to the next tier.

### 🧠 Smart Diagnostics
When things fail, Pokebro instantly:
- Detects what's wrong (missing config, Docker not running, SSH key invalid, etc.)
- Shows the exact problem
- Suggests exactly how to fix it
- Tests your system before attempting connection

### 💻 Dual Interface
- **Rich TUI** - Terminal UI inspired by OpenCode (Phase 2)
- **Web Dashboard** - Browser-based control panel (Phase 3)

## Quick Start

### Requirements
- Python 3.10+
- Linux (native), with future support for macOS/Windows
- For SSH mode: SSH access to target server
- For Docker mode: Docker installed

### Installation

```bash
git clone https://github.com/pampaparian/pokebro.git
cd pokebro

# Create virtual environment
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

### Configuration

1. Copy the example configuration:
```bash
cp .env.example .env
```

2. Edit `.env` with your settings:
```env
# === AUTHENTICATION ===
POKE_API_KEY=your-jwt-token-here

# === CONNECTION MODE ===
POKEBRO_MODE=auto          # auto, gate, pc, or ssh
POKEBRO_HOST=0.0.0.0
POKEBRO_PORT=8888

# === GATE MODE (macOS) ===
GATE_ENABLED=true
GATE_TUNNEL_ENABLED=false

# === PC MODE (Docker) ===
PC_ENABLED=true
PC_DOCKER_IMAGE=poke-pc:latest

# === SSH MODE ===
SSH_ENABLED=true
SSH_HOST=localhost
SSH_PORT=22
SSH_USER=your-username
SSH_CONNECT_TIMEOUT=10
SSH_COMMAND_TIMEOUT=30
# Use ONE of:
# SSH_PASSWORD=your-password
# SSH_KEY_PATH=/path/to/private/key
# SSH_KEY_PATH=/home/user/.ssh/id_rsa

# === DIAGNOSTICS & LOGGING ===
LOG_LEVEL=INFO
DIAGNOSTICS_ENABLED=true
AUTO_FIX_SUGGESTIONS=true
```

### Running Pokebro

```bash
# Run with auto mode selection
python3 -m src.main

# Or specify a mode
python3 -m src.main --mode ssh

# Start the server
./scripts/start.sh
```

## Architecture

### Core Components

**`core/config_manager.py`**
- Unified configuration loading
- Pydantic-based validation
- Environment variable override support
- Zero configuration duplication

**`core/auth_manager.py`**
- Single JWT token validation
- Secure token handling (masked in logs)
- Auth header generation
- Token expiry checking

**`core/connection_manager.py`**
- Tiered fallback strategy implementation
- Automatic mode detection
- Connection health checking
- Retry logic with exponential backoff
- Connection history tracking

**`core/diagnostics.py`**
- Pre-flight system checks
- Dependency availability detection
- Port reachability testing
- Configuration validation
- Actionable error suggestions

### Connection Modes

**`modes/ssh.py`**
- Paramiko-based SSH implementation
- Key and password authentication
- Remote command execution
- Server information retrieval
- Connection timeout handling

**`modes/gate.py`** (Stub - Phase 2)
- macOS native bridge
- Local command execution
- File access
- Screenshot capability

**`modes/pc.py`** (Stub - Phase 2)
- Docker-based containerized environment
- Interactive terminal sessions
- Volume mounting
- Sandbox security

### User Interfaces

**`tui/`** (Scaffolding - Phase 2)
- Rich terminal UI
- Interactive dashboards
- Real-time status
- Configuration wizard

**`web/`** (Scaffolding - Phase 3)
- FastAPI backend
- Web UI dashboard
- REST API
- WebSocket for real-time updates

## Security

### Best Practices
- ✅ Single JWT (`POKE_API_KEY`) - no scattered credentials
- ✅ Masked logging - tokens never appear in logs
- ✅ SSH key file permissions validated
- ✅ Secure environment variable handling
- ✅ No credentials in `.env` example file
- ✅ Timeout protection on all operations

### Recommendations
- Never commit `.env` files or SSH keys to git
- Rotate `POKE_API_KEY` regularly
- Restrict SSH account to minimum permissions needed
- Use key-based auth instead of passwords when possible
- Keep Pokebro and dependencies updated

## Development Roadmap

### Phase 1 ✅ (Foundation - Current)
- [x] Unified configuration system
- [x] Single JWT authentication
- [x] Connection manager with fallback strategy
- [x] SSH mode (complete)
- [x] Diagnostics engine
- [x] Error handling

### Phase 2 (Rich TUI + Gate/PC)
- [ ] Rich terminal UI (OpenCode-inspired)
- [ ] Interactive configuration wizard
- [ ] Real-time connection status dashboard
- [ ] Gate mode (macOS) implementation
- [ ] PC mode (Docker) implementation
- [ ] Advanced error visualization

### Phase 3 (Web Dashboard + Polish)
- [ ] FastAPI web backend
- [ ] React/Vue web UI
- [ ] WebSocket real-time updates
- [ ] Advanced logging viewer
- [ ] Integration health scores
- [ ] Auto-update mechanism
- [ ] Multi-instance support

## Attribution

Pokebro is inspired by and consolidates the functionality of:
- **poke-gate** - Local macOS bridge
- **poke-pc** - Docker/PC containerized bridge
- **poke-ssh-bridge-mcp** - Remote SSH bridge

This is a clean architectural redesign focused on end-user simplicity and unified experience.

## Troubleshooting

### SSH Connection Refused
```bash
# Check if SSH is running
sudo service ssh status

# Start SSH
sudo service ssh start

# Verify port 22 is listening
sudo ss -tlnp | grep ssh
```

### Authentication Failed
```bash
# Verify your POKE_API_KEY is correct
echo $POKE_API_KEY

# Check token expiry
python3 -c "from src.core.auth_manager import AuthManager; AuthManager().validate_token()"
```

### Configuration Issues
```bash
# Validate your .env file
python3 -m src.main --validate-config

# Run diagnostics
python3 -m src.main --diagnostics
```

## License

MIT License - See LICENSE file for details

## Support

For issues, questions, or contributions, please open an issue on GitHub.

---

**Built with ❤️ for end-users who just want it to work.**