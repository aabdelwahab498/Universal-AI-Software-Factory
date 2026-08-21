"""
Real Process Runner & TCP Port Readiness Poller (v1.0.0)
Spawns background processes via subprocess.Popen, polls TCP readiness,
and guarantees clean process termination without leaving orphan processes.
"""

from __future__ import annotations
import os
import socket
import subprocess
import sys
import time
from typing import List, Optional, Tuple

from .runtime_errors import ProcessStartupError, PortBindError
from .runtime_result import ProcessStartupResult, RuntimeLevelStatus


def find_free_port(host: str = "127.0.0.1") -> int:
    """Finds an available ephemeral port on localhost by binding to port 0."""
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.bind((host, 0))
        s.listen(1)
        port = s.getsockname()[1]
    return port


class ProcessRunner:
    """
    Manages background OS process lifecycle for real runtime verification.
    Guarantees clean process cleanup in finally blocks.
    """

    def __init__(
        self,
        command: List[str],
        working_dir: str,
        env: Optional[dict] = None,
        port: Optional[int] = None,
        host: str = "127.0.0.1",
        artifact_path: Optional[str] = None,
        artifact_sha256: Optional[str] = None,
    ):
        self.command = command
        self.working_dir = working_dir
        self.env = env or os.environ.copy()
        self.host = host
        self.port = port or find_free_port(host)
        self.artifact_path = artifact_path
        self.artifact_sha256 = artifact_sha256
        self.process: Optional[subprocess.Popen] = None
        self.start_time: float = 0.0

    def verify_port_ownership(self) -> bool:
        """Verifies via OS socket table (netstat -ano) that self.process.pid owns self.port."""
        if self.process is None or self.process.pid is None:
            return False
        try:
            out = subprocess.check_output(["netstat", "-ano"], text=True)
            port_str = f":{self.port}"
            target_pid_str = str(self.process.pid)
            for line in out.splitlines():
                if "LISTENING" in line and port_str in line:
                    parts = line.strip().split()
                    if len(parts) >= 5 and parts[-1] == target_pid_str:
                        return True
            return False
        except Exception:
            return False

    def start(self) -> int:
        """Spawns the background OS process."""
        if self.process is not None:
            raise ProcessStartupError("Process is already running.")

        self.start_time = time.time()
        try:
            self.process = subprocess.Popen(
                self.command,
                cwd=self.working_dir,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True,
                env=self.env,
            )
            return self.process.pid
        except Exception as e:
            raise ProcessStartupError(
                f"Failed to spawn background process '{' '.join(self.command)}': {e}"
            ) from e

    def wait_until_ready(self, timeout: float = 10.0, poll_interval: float = 0.2) -> ProcessStartupResult:
        """
        Polls the process and TCP port until the port accepts connections or timeout expires.
        """
        if self.process is None:
            raise ProcessStartupError("Process has not been started.")

        deadline = time.time() + timeout
        while time.time() < deadline:
            # Check if process exited early with error
            retcode = self.process.poll()
            if retcode is not None:
                stdout, stderr = self.process.communicate()
                duration = time.time() - self.start_time
                return ProcessStartupResult(
                    status=RuntimeLevelStatus.FAILED,
                    command=self.command,
                    working_dir=self.working_dir,
                    pid=self.process.pid,
                    exit_code=retcode,
                    port=self.port,
                    duration_seconds=duration,
                    stdout=stdout,
                    stderr=stderr,
                    error_message=f"Process exited prematurely with code {retcode}.",
                    artifact_path=self.artifact_path,
                    artifact_sha256=self.artifact_sha256,
                )

            # Test TCP connection to target port
            s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            s.settimeout(0.5)
            try:
                res = s.connect_ex((self.host, self.port))
                if res == 0:
                    duration = time.time() - self.start_time
                    ownership_proven = self.verify_port_ownership()
                    return ProcessStartupResult(
                        status=RuntimeLevelStatus.PROVEN,
                        command=self.command,
                        working_dir=self.working_dir,
                        pid=self.process.pid,
                        exit_code=None,
                        port=self.port,
                        duration_seconds=duration,
                        error_message="",
                        artifact_path=self.artifact_path,
                        artifact_sha256=self.artifact_sha256,
                        port_ownership_proven=ownership_proven,
                    )
            except Exception:
                pass
            finally:
                s.close()

            time.sleep(poll_interval)

        duration = time.time() - self.start_time
        # Timed out waiting for port
        self.stop()
        return ProcessStartupResult(
            status=RuntimeLevelStatus.FAILED,
            command=self.command,
            working_dir=self.working_dir,
            port=self.port,
            duration_seconds=duration,
            error_message=f"Process failed to bind/listen on {self.host}:{self.port} within {timeout}s.",
        )

    def stop(self) -> Tuple[str, str]:
        """Gracefully terminates process with forced kill fallback."""
        if self.process is None:
            return "", ""

        stdout, stderr = "", ""
        try:
            if self.process.poll() is None:
                self.process.terminate()
                try:
                    stdout, stderr = self.process.communicate(timeout=1.0)
                except subprocess.TimeoutExpired:
                    self.process.kill()
                    stdout, stderr = self.process.communicate(timeout=2.0)
            else:
                stdout, stderr = self.process.communicate()
        except Exception:
            if self.process and self.process.poll() is None:
                try:
                    self.process.kill()
                except Exception:
                    pass
        finally:
            self.process = None

        return stdout or "", stderr or ""
