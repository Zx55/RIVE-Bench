"""Run the offline Python runtime with case-only mounts."""

import asyncio
import os
import signal
import sys
from contextlib import suppress
from pathlib import Path


async def compute(
    bwrap: str,
    workspace: Path,
    deadline: float | None,
    vision: tuple[Path, Path] | None = None,
    script: Path | None = None,
) -> dict[str, str | int]:
    python_env = Path(sys.executable).absolute().parent.parent
    command = [
        bwrap,
        "--unshare-net",
        "--die-with-parent",
        "--unshare-pid",
        "--clearenv",
        "--dev",
        "/dev",
        "--tmpfs",
        "/tmp",
    ]
    for path in ("/usr", "/bin", "/lib", "/lib64"):
        if Path(path).exists():
            command += ["--ro-bind", path, path]
    if vision:
        socket, outputs = vision
        api = Path(__file__).resolve().parents[1] / "tools" / "vision_tools.py"
        command += [
            "--ro-bind",
            str(api),
            "/opt/vision-api/vision_tools.py",
            "--ro-bind",
            str(socket),
            "/opt/vision-api/worker.sock",
            "--ro-bind",
            str(outputs),
            "/benchmark/vision_outputs",
        ]
    entrypoint = "work/analysis.py"
    if script is not None:
        entrypoint = "/benchmark/analysis.py"
        command += ["--ro-bind", str(script), entrypoint]
    command += [
        "--ro-bind",
        str(python_env),
        "/opt/python",
        "--ro-bind",
        str(workspace / "images"),
        "/benchmark/images",
        "--bind",
        str(workspace / "work"),
        "/benchmark/work",
        "--chdir",
        "/benchmark",
        "--setenv",
        "PATH",
        "/opt/python/bin:/usr/bin:/bin",
        "/opt/python/bin/python",
        "-I",
        "-c",
        "import runpy, sys; sys.path.insert(0, '/opt/vision-api'); "
        f"runpy.run_path({entrypoint!r}, run_name='__main__')",
    ]
    process = await asyncio.create_subprocess_exec(
        *command,
        stdin=asyncio.subprocess.DEVNULL,
        stdout=asyncio.subprocess.PIPE,
        stderr=asyncio.subprocess.STDOUT,
        start_new_session=True,
    )
    assert process.stdout is not None
    try:
        async with asyncio.timeout_at(deadline):
            try:
                await process.stdout.readexactly(64 * 1024 + 1)
            except asyncio.IncompleteReadError as error:
                output = error.partial
            else:
                return {
                    "stdout": "",
                    "stderr": "Output limit exceeded.\n",
                    "exit_code": 1,
                }
            await process.wait()
            return {
                "stdout": output.decode(errors="replace"),
                "stderr": "",
                "exit_code": process.returncode or 0,
            }
    except TimeoutError:
        return {"stdout": "", "stderr": "Python timed out.\n", "exit_code": 1}
    finally:
        if not process.stdout.at_eof() or process.returncode is None:
            with suppress(ProcessLookupError):
                os.killpg(process.pid, signal.SIGKILL)
            await process.communicate()
