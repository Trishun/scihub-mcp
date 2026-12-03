import importlib
import os
import sys
import unittest
from argparse import Namespace
from unittest.mock import patch

import fastmcp

from scihub_mcp import config, server


class TransportConfigurationTests(unittest.TestCase):
    def test_default_host_is_loopback(self) -> None:
        with patch.dict(os.environ, {}, clear=True), patch.object(
            sys, "argv", ["scihub-mcp"]
        ):
            importlib.reload(config)
            try:
                self.assertEqual(config.parse_args().host, "127.0.0.1")
            finally:
                importlib.reload(config)

    def test_configure_server_normalizes_endpoint_paths(self) -> None:
        args = Namespace(
            host="127.0.0.1",
            port=8123,
            streamable_http_path="custom/mcp/",
            sse_path="events/",
            message_path="messages",
        )
        with (
            patch.object(fastmcp.settings, "host", "127.0.0.1"),
            patch.object(fastmcp.settings, "port", 8000),
            patch.object(fastmcp.settings, "streamable_http_path", "/mcp"),
            patch.object(fastmcp.settings, "sse_path", "/sse"),
            patch.object(fastmcp.settings, "message_path", "/messages/"),
        ):
            config.configure_server(args)

            self.assertEqual(fastmcp.settings.host, "127.0.0.1")
            self.assertEqual(fastmcp.settings.port, 8123)
            self.assertEqual(fastmcp.settings.streamable_http_path, "/custom/mcp")
            self.assertEqual(fastmcp.settings.sse_path, "/events")
            self.assertEqual(fastmcp.settings.message_path, "/messages/")

    def test_mount_path_option_is_not_supported(self) -> None:
        with patch.object(sys, "argv", ["scihub-mcp", "--mount-path", "/api"]):
            with self.assertRaises(SystemExit):
                config.parse_args()

    def test_sse_run_does_not_pass_mount_path(self) -> None:
        args = Namespace(
            transport="sse",
            host="127.0.0.1",
            port=8000,
            streamable_http_path="/mcp",
        )
        with (
            patch.object(server, "parse_args", return_value=args),
            patch.object(server, "configure_server"),
            patch.object(server.mcp, "run") as run,
        ):
            server.main()

        run.assert_called_once_with(transport="sse", show_banner=False)


if __name__ == "__main__":
    unittest.main()