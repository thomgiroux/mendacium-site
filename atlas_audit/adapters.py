"""Client boundaries. Never look up provider credentials or follow redirects."""

from contextlib import contextmanager
from http.client import HTTPConnection, HTTPSConnection
from pathlib import Path
from urllib.parse import urlsplit
import subprocess, time, socket, os, json, hashlib

SETTINGS = {"temperature": 0, "seed": 42, "max_tokens": 4}


def filehash(path):
    with open(path, "rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def endpoint(url, model, *, remote=False, headers=None, choice=False):
    u = urlsplit(url)
    if (
        u.username is not None
        or u.password is not None
        or u.query
        or u.fragment
        or not u.hostname
        or u.scheme not in ("http", "https")
    ):
        raise ValueError("Expected a clean OpenAI-compatible URL")
    if u.hostname not in ("127.0.0.1", "::1", "localhost") and not (
        remote and u.scheme == "https"
    ):
        raise ValueError("Remote inference requires explicit opt-in and HTTPS")
    path = u.path.rstrip("/")
    if not path.endswith("/chat/completions"):
        path += "/chat/completions"

    def ask(prompt):
        conn = (HTTPSConnection if u.scheme == "https" else HTTPConnection)(
            u.hostname, u.port, timeout=90
        )
        body = dict(
            model=model, messages=[{"role": "user", "content": prompt}], **SETTINGS
        )
        if choice:
            allowed = (
                "ABCDEF"
                if "AND evidence:" in prompt
                else "AB"
                if prompt.startswith("Premise:")
                else "ABC"
            )
            body["grammar"] = f"root ::= [{allowed}]"
        try:
            conn.request(
                "POST",
                path,
                json.dumps(body),
                {"Content-Type": "application/json", **(headers or {})},
            )
            response = conn.getresponse()
            if response.status != 200:
                raise RuntimeError(f"Endpoint status {response.status}")
            info = json.loads(response.read(1 << 20))
            reply = info["choices"][0]["message"]["content"]
            if not isinstance(reply, str):
                raise ValueError("Expected text")
            return reply
        finally:
            conn.close()

    return ask


@contextmanager
def local(server, weights, model, *, choice=False, return_url=False):
    binary = Path(server).resolve(strict=True)
    weights = Path(weights).resolve(strict=True)
    with socket.socket() as sock:
        sock.bind(("127.0.0.1", 0))
        port = sock.getsockname()[1]
    args = [
        str(binary),
        "-m",
        str(weights),
        "--alias",
        model,
        "--host",
        "127.0.0.1",
        "--port",
        str(port),
        "-c",
        "1024",
        "-np",
        "1",
        "-t",
        "2",
        "--no-webui",
    ]
    proc = subprocess.Popen(
        args, env={"LD_LIBRARY_PATH": str(binary.parent)}, stdout=subprocess.DEVNULL
    )
    try:
        for _ in range(600):
            if proc.poll() is not None:
                raise RuntimeError("llama-server exited")
            conn = HTTPConnection("127.0.0.1", port, timeout=2)
            try:
                conn.request("GET", "/health")
                if conn.getresponse().status == 200:
                    break
            except OSError:
                pass
            finally:
                conn.close()
            time.sleep(0.1)
        else:
            raise TimeoutError("model startup")
        url = f"http://127.0.0.1:{port}/v1"
        yield url if return_url else endpoint(url, model, choice=choice)
    finally:
        proc.terminate()
        try:
            proc.wait(timeout=5)
        except subprocess.TimeoutExpired:
            proc.kill()
            proc.wait()
