import threading
import time
import os
from typing import Optional, Dict, Any
import paramiko
from sshbridge import _connect_client

class SSHHealthStatus:
    def __init__(self):
        self.healthy = False
        self.reason = "Not checked yet"
        self.whoami = None
        self.time = None

    def to_dict(self) -> Dict[str, Any]:
        return {
            "healthy": self.healthy,
            "reason": self.reason,
            "whoami": self.whoami,
            "last_checked": self.time,
        }

class SSHHealthCache:
    def __init__(self, host, port, username, password=None, private_key=None, private_key_path=None, passphrase=None):
        self.host = host
        self.port = port
        self.username = username
        self.password = password
        self.private_key = private_key
        self.private_key_path = private_key_path
        self.passphrase = passphrase
        self.lock = threading.Lock()
        self.status: SSHHealthStatus = SSHHealthStatus()
        self.checked = False

    def _check(self):
        now = int(time.time())
        status = SSHHealthStatus()
        try:
            client = _connect_client(
                host=self.host, port=self.port, username=self.username,
                password=self.password, private_key=self.private_key,
                private_key_path=self.private_key_path, passphrase=self.passphrase,
                connect_timeout=10,
            )
            try:
                stdin, stdout, stderr = client.exec_command("whoami", timeout=10)
                output = stdout.read().decode().strip()
                status.healthy = True
                status.reason = "ok"
                status.whoami = output
            finally:
                client.close()
        except paramiko.ssh_exception.AuthenticationException:
            status.healthy = False
            status.reason = "authentication_failed"
        except Exception as exc:
            status.healthy = False
            status.reason = f"error: {str(exc)}"
        status.time = now
        with self.lock:
            self.status = status
            self.checked = True

    def get_status(self) -> SSHHealthStatus:
        with self.lock:
            if not self.checked:
                self._check()
            return self.status

    def force_invalidate(self):
        with self.lock:
            self.checked = False
