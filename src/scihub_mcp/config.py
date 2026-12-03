import argparse
import logging
import os

import fastmcp

SUPPORTED_TRANSPORTS = ("stdio", "sse", "streamable-http")


def _read_int_env(name: str, fallback: int) -> int:
    value = os.getenv(name)
    if value is None:
        return fallback
    try:
        return int(value)
    except ValueError:
        logging.warning("Invalid %s value %r. Falling back to %d.", name, value, fallback)
        return fallback


def _normalize_path(path: str, trailing_slash: bool = False) -> str:
    normalized = path if path.startswith("/") else f"/{path}"
    if trailing_slash and not normalized.endswith("/"):
        return f"{normalized}/"
    if not trailing_slash and normalized != "/" and normalized.endswith("/"):
        return normalized.rstrip("/")
    return normalized


def _read_transport_env() -> str:
    # https://github.com/JackKuo666/Sci-Hub-MCP-Server/pull/10 sets streamable-http as default;
    # changed to stdio to preserve backward compatibility with w8s
    transport = os.getenv("MCP_TRANSPORT", "stdio").strip().lower()
    if transport not in SUPPORTED_TRANSPORTS:
        logging.warning(
            "Invalid MCP_TRANSPORT value %r. Falling back to %s.",
            transport,
            "stdio",
        )
        return "stdio"
    return transport


_DEFAULT_TRANSPORT = _read_transport_env()
_DEFAULT_HOST = os.getenv("MCP_HOST", "127.0.0.1")
_DEFAULT_PORT = _read_int_env("MCP_PORT", 8000)
_DEFAULT_SSE_PATH = _normalize_path(os.getenv("MCP_SSE_PATH", "/sse"))
_DEFAULT_MESSAGE_PATH = _normalize_path(os.getenv("MCP_MESSAGE_PATH", "/messages/"), trailing_slash=True)
_DEFAULT_STREAMABLE_HTTP_PATH = _normalize_path(os.getenv("MCP_STREAMABLE_HTTP_PATH", "/mcp"))


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Sci-Hub MCP server")
    parser.add_argument(
        "--transport",
        choices=SUPPORTED_TRANSPORTS,
        default=_DEFAULT_TRANSPORT,
        help="MCP transport to run",
    )
    parser.add_argument("--host", default=_DEFAULT_HOST, help="Bind host for network transports")
    parser.add_argument("--port", type=int, default=_DEFAULT_PORT, help="Bind port for network transports")
    parser.add_argument(
        "--streamable-http-path",
        default=_DEFAULT_STREAMABLE_HTTP_PATH,
        help="HTTP path used for streamable-http transport",
    )
    parser.add_argument("--sse-path", default=_DEFAULT_SSE_PATH, help="HTTP path used for SSE transport")
    parser.add_argument(
        "--message-path",
        default=_DEFAULT_MESSAGE_PATH,
        help="Message path used by SSE transport",
    )
    return parser.parse_args()


def configure_server(args: argparse.Namespace) -> None:
    fastmcp.settings.host = args.host
    fastmcp.settings.port = args.port
    fastmcp.settings.streamable_http_path = _normalize_path(args.streamable_http_path)
    fastmcp.settings.sse_path = _normalize_path(args.sse_path)
    fastmcp.settings.message_path = _normalize_path(args.message_path, trailing_slash=True)
