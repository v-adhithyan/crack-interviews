"""Disposable Docker execution for untrusted coding-platform submissions."""

import io
import os
import shlex
import signal
import subprocess
import sys
import tarfile
import tempfile
import time
from pathlib import Path

import docker
from django.conf import settings
from docker.errors import DockerException


OUTPUT_LIMIT_BYTES = 1024 * 1024


class SandboxUnavailable(RuntimeError):
    pass


def _archive(files):
    archive = io.BytesIO()
    with tarfile.open(fileobj=archive, mode="w") as bundle:
        for name, content in files.items():
            data = content.encode("utf-8")
            info = tarfile.TarInfo(name)
            info.size = len(data)
            info.mode = 0o444
            bundle.addfile(info, io.BytesIO(data))
    archive.seek(0)
    return archive


def _read_container_file(container, path):
    result = container.exec_run(["head", "-c", str(OUTPUT_LIMIT_BYTES + 1), path])
    if result.exit_code != 0:
        return ""
    data = result.output
    if len(data) > OUTPUT_LIMIT_BYTES:
        return data[:OUTPUT_LIMIT_BYTES].decode("utf-8", errors="replace") + "\n[output truncated]"
    return data.decode("utf-8", errors="replace")


def _read_memory(container):
    try:
        return int(_read_container_file(container, "/workspace/memory.txt").strip())
    except (ValueError, DockerException):
        return 0


def run_in_sandbox(files, command, stdin="", timeout_seconds=None):
    """Run code in Docker, or in a test-only subprocess when explicitly configured."""
    if getattr(settings, "TESTING", False) and settings.CODE_RUNNER_MODE == "subprocess":
        return _run_subprocess_for_tests(files, command, stdin, timeout_seconds)

    try:
        client = docker.from_env(timeout=3)
        container = client.containers.create(
            image=settings.CODE_RUNNER_IMAGE,
            command=["sleep", "infinity"],
            user="65534:65534",
            working_dir="/workspace",
            network_disabled=True,
            mem_limit=settings.CODE_MEMORY_LIMIT,
            nano_cpus=int(settings.CODE_CPU_LIMIT * 1_000_000_000),
            pids_limit=settings.CODE_PROCESS_LIMIT,
            cap_drop=["ALL"],
            security_opt=["no-new-privileges:true"],
            tmpfs={
                "/workspace": "rw,nosuid,size=16m,uid=65534,gid=65534",
                "/tmp": "rw,noexec,nosuid,size=16m,uid=65534,gid=65534",
                "/var/tmp": "rw,noexec,nosuid,size=8m,uid=65534,gid=65534",
                "/dev/shm": "rw,noexec,nosuid,size=8m,uid=65534,gid=65534",
            },
            stdin_open=False,
            tty=False,
            labels={"com.crack-interviews.sandbox": "submission"},
        )
        container.put_archive("/opt", _archive({**files, "input.txt": stdin}))
        container.start()
        execution = client.api.exec_create(container.id, ["sh", "-c", command], stdout=False, stderr=False)
        client.api.exec_start(execution["Id"], detach=True)
        deadline = time.monotonic() + (timeout_seconds or settings.CODE_TIMEOUT_SECONDS)
        while True:
            result = client.api.exec_inspect(execution["Id"])
            if not result["Running"]:
                break
            if time.monotonic() >= deadline:
                container.kill()
                raise TimeoutError("Execution timed out.")
            time.sleep(0.05)
        stdout = _read_container_file(container, "/workspace/stdout.txt")
        stderr = _read_container_file(container, "/workspace/stderr.txt")
        memory_kb = _read_memory(container)
        return int(result.get("ExitCode", 1)), stdout, stderr, memory_kb
    except TimeoutError:
        raise
    except DockerException as exc:
        raise SandboxUnavailable(f"Code sandbox is unavailable: {exc}") from exc
    finally:
        if "container" in locals():
            try:
                container.remove(force=True)
            except DockerException:
                pass
        if "client" in locals():
            client.close()


def _run_subprocess_for_tests(files, command, stdin, timeout_seconds):
    """Fast local test backend; never use this for submitted or production code."""
    with tempfile.TemporaryDirectory(prefix="hackerleap-test-runner-") as temp_dir:
        root = Path(temp_dir)
        source_dir = root / "opt"
        workspace_dir = root / "workspace"
        bin_dir = root / "bin"
        source_dir.mkdir()
        workspace_dir.mkdir()
        bin_dir.mkdir()

        for name, content in {**files, "input.txt": stdin}.items():
            path = source_dir / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(content, encoding="utf-8")
            path.chmod(0o444)

        timeout_shim = bin_dir / "timeout"
        timeout_shim.write_text(
            "#!/usr/bin/env python3\n"
            "import os, signal, subprocess, sys\n"
            "duration = float(sys.argv[1].removesuffix('s'))\n"
            "process = subprocess.Popen(sys.argv[2:], start_new_session=True)\n"
            "try:\n"
            "    status = process.wait(timeout=duration)\n"
            "except subprocess.TimeoutExpired:\n"
            "    os.killpg(process.pid, signal.SIGKILL)\n"
            "    process.wait()\n"
            "    status = 124\n"
            "sys.exit(status)\n",
            encoding="utf-8",
        )
        timeout_shim.chmod(0o755)

        # The production runner image exposes `python`; macOS hosts commonly
        # provide only `python3`. Match the runner command without depending on
        # a user-installed alias.
        (bin_dir / "python").symlink_to(sys.executable)
        (bin_dir / "python3").symlink_to(sys.executable)

        command = command.replace("/opt", shlex.quote(str(source_dir)))
        command = command.replace("/workspace", shlex.quote(str(workspace_dir)))
        environment = {
            "PATH": f"{bin_dir}{os.pathsep}{os.environ.get('PATH', '')}",
            "HOME": str(root),
            "TMPDIR": str(root),
            "TEMP": str(root),
            "TMP": str(root),
            "LC_ALL": "C.UTF-8",
        }
        process = subprocess.Popen(
            ["sh", "-c", command],
            cwd=workspace_dir,
            env=environment,
            stdin=subprocess.DEVNULL,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            start_new_session=True,
            text=True,
        )
        try:
            process.communicate(timeout=timeout_seconds or settings.CODE_TIMEOUT_SECONDS)
        except subprocess.TimeoutExpired:
            os.killpg(process.pid, signal.SIGKILL)
            process.communicate()
            raise TimeoutError("Execution timed out.")

        stdout = _read_test_output(workspace_dir / "stdout.txt")
        stderr = _read_test_output(workspace_dir / "stderr.txt")
        return process.returncode, stdout, stderr, 0


def _read_test_output(path):
    try:
        data = path.read_bytes()[:OUTPUT_LIMIT_BYTES + 1]
    except OSError:
        return ""
    if len(data) > OUTPUT_LIMIT_BYTES:
        return data[:OUTPUT_LIMIT_BYTES].decode("utf-8", errors="replace") + "\n[output truncated]"
    return data.decode("utf-8", errors="replace")

