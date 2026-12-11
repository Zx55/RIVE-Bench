"""A dedicated Sign in with ChatGPT registration for the harness evaluator."""

import argparse
import base64
import hmac
import json
import os
import secrets
import tempfile
import time
from hashlib import sha256
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
from typing import Any, Self
from urllib.parse import parse_qs, urlencode, urlsplit
from urllib.request import getproxies
from uuid import UUID, uuid4

import httpx

ISSUER = "https://auth.openai.com"
RESOURCE = "https://api.openai.com/v1"
AUTHORIZE = f"{ISSUER}/api/accounts/authorize"
TOKEN = f"{ISSUER}/api/accounts/oauth/token"
JWKS = f"{ISSUER}/.well-known/jwks.json"
SCOPES = "openid profile email offline_access resource.invoke chatgpt.tokens.use.direct"
REQUIRED_SCOPE = "chatgpt.tokens.use.direct"
MODEL = "gpt-5.6-sol"


def private_dir() -> Path:
    config = Path(os.environ.get("XDG_CONFIG_HOME") or Path.home() / ".config")
    path = config / "gca-verify-harness"
    path.mkdir(mode=0o700, parents=True, exist_ok=True)
    if path.is_symlink() or path.stat().st_mode & 0o077:
        raise ValueError("The GCA authorization directory must be private.")
    return path


def save(path: Path, value: dict[str, Any]) -> None:
    fd, name = tempfile.mkstemp(dir=path.parent)
    try:
        with os.fdopen(fd, "w") as file:
            json.dump(value, file)
            file.write("\n")
        os.replace(name, path)
    finally:
        Path(name).unlink(missing_ok=True)


def load(path: Path) -> dict[str, Any]:
    if path.is_symlink() or path.stat().st_mode & 0o077:
        raise ValueError("The GCA credential file must be private.")
    return json.loads(path.read_text())


def host_identifier(path: Path) -> str:
    if path.exists():
        host_id = load(path)["host_id"]
        if host_id.startswith("urn:uuid:") and UUID(host_id).version == 4:
            return host_id

    host_id = uuid4().urn
    save(path, {"host_id": host_id})
    return host_id


def proxy() -> str | None:
    return getproxies().get("https")


def oauth_request(client: httpx.Client, fields: dict[str, str]) -> dict[str, Any]:
    response = client.post(TOKEN, data=fields)
    if not response.is_success:
        raise ValueError(f"ChatGPT authorization returned HTTP {response.status_code}.")
    return response.json()


def validate_id(
    client: httpx.Client, token: str, client_id: str, nonce: str
) -> dict[str, Any]:
    import jwt

    keys = client.get(JWKS)
    keys.raise_for_status()
    matching = [
        row
        for row in keys.json()["keys"]
        if row["kid"] == jwt.get_unverified_header(token).get("kid")
    ]
    if len(matching) != 1:
        raise ValueError("The ChatGPT signing key could not be verified.")
    claims = jwt.decode(
        token,
        key=jwt.PyJWK.from_dict(matching[0]).key,
        algorithms=["RS256"],
        audience=client_id,
        issuer=ISSUER,
        options={"require": ["iss", "aud", "exp", "sub", "nonce"]},
    )
    if not hmac.compare_digest(claims["nonce"], nonce):
        raise ValueError("ChatGPT returned a mismatched sign-in nonce.")
    return claims


def model_visible(client: httpx.Client, access_token: str) -> bool:
    response = client.get(
        f"{RESOURCE}/models", headers={"Authorization": f"Bearer {access_token}"}
    )
    if not response.is_success:
        raise ValueError(
            f"The subscription model catalog returned HTTP {response.status_code}."
        )
    data = response.json()
    return any(
        row.get("slug", row.get("id")) == MODEL
        for row in data.get("models", data.get("data", []))
    )


def sign_in(port: int, offer_file: Path | None) -> None:
    folder = private_dir()
    host_id = host_identifier(folder / "host.json")
    state, nonce, verifier = (secrets.token_urlsafe(48) for _ in range(3))
    challenge = (
        base64.urlsafe_b64encode(sha256(verifier.encode()).digest())
        .decode()
        .rstrip("=")
    )
    path = "/auth/callback"
    redirect = f"http://127.0.0.1:{port}{path}"
    fields = {
        "client_id": "dynamic_agent_client",
        "agent_name_hint": "GCA Verify Benchmark",
        "ext_agent_host_id": host_id,
        "response_type": "code",
        "redirect_uri": redirect,
        "scope": SCOPES,
        "resource": RESOURCE,
        "state": state,
        "nonce": nonce,
        "code_challenge_method": "S256",
        "code_challenge": challenge,
    }
    outcome: dict[str, str] = {}

    class Callback(BaseHTTPRequestHandler):
        def log_message(self: Self, *_args: object) -> None:
            pass

        def do_GET(self: Self) -> None:
            url = urlsplit(self.path)
            query = parse_qs(url.query)
            received = query.get("state", [""])[0]
            if url.path != path or not hmac.compare_digest(received, state):
                self.send_error(400, "Invalid authorization callback")
                return
            for key in ("code", "client_id", "error"):
                if key in query:
                    outcome[key] = query[key][0]
            if not outcome:
                self.send_error(400, "Missing authorization result")
                return
            self.send_response(200)
            self.send_header("Content-Type", "text/plain; charset=utf-8")
            self.send_header("Cache-Control", "no-store")
            self.send_header("Referrer-Policy", "no-referrer")
            self.end_headers()
            self.wfile.write(
                b"Authorization received. Return to the benchmark terminal."
            )

    with HTTPServer(("127.0.0.1", port), Callback) as server:
        server.timeout = 1
        authorization_url = f"{AUTHORIZE}?{urlencode(fields)}"
        if offer_file:
            save(offer_file, {"url": authorization_url, "callback": redirect})
        print(f"Continue with ChatGPT:\n{authorization_url}", flush=True)
        deadline = time.monotonic() + 1800
        while not outcome and time.monotonic() < deadline:
            server.handle_request()

    if "error" in outcome:
        raise ValueError("ChatGPT authorization was declined or unavailable.")
    client_id = outcome.get("client_id", "")
    if not client_id.startswith("oaiapp_") or not outcome.get("code"):
        raise ValueError("ChatGPT did not return an issued client registration.")
    with httpx.Client(proxy=proxy(), trust_env=False, timeout=30) as client:
        result = oauth_request(
            client,
            {
                "grant_type": "authorization_code",
                "client_id": client_id,
                "code": outcome["code"],
                "code_verifier": verifier,
                "redirect_uri": redirect,
                "resource": RESOURCE,
            },
        )
        claims = validate_id(client, result["id_token"], client_id, nonce)
        scopes = set(result.get("scope", "").split())
        if REQUIRED_SCOPE not in scopes:
            raise ValueError("The signed-in account did not grant ChatGPT plan usage.")
        access_token = result["access_token"]
        record = {
            "client_id": client_id,
            "issuer": ISSUER,
            "account_subject": claims["sub"],
            "id_token": result["id_token"],
            "access_token": access_token,
            "refresh_token": result["refresh_token"],
            "scopes": sorted(scopes),
            "expires_at": time.time() + int(result["expires_in"]),
        }
        save(folder / "plan.json", record)
        if not model_visible(client, access_token):
            raise ValueError(f"The authorized subscription does not list {MODEL}.")
    print(
        f"ChatGPT plan authorized and {MODEL} found in its model catalog.", flush=True
    )


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--port", type=int, default=17855)
    parser.add_argument("--offer-file", type=Path)
    args = parser.parse_args()
    try:
        sign_in(args.port, args.offer_file)
    except (OSError, ValueError, KeyError, httpx.HTTPError) as error:
        parser.exit(1, f"ChatGPT sign-in failed ({type(error).__name__}).\n")


if __name__ == "__main__":
    main()
