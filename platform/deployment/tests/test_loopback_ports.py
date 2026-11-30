"""Port preflight follows the native network's loopback-only published bindings."""
import socket
import unittest

import dev


class LoopbackPorts(unittest.TestCase):
    def test_nonselected_address_does_not_block_loopback_publication(self):
        with socket.socket(socket.AF_INET) as unrelated:
            unrelated.bind(('127.0.0.2', 0))
            port = unrelated.getsockname()[1]
            with dev.free_ports({'database': port}):
                pass

    def test_wildcard_listener_still_blocks_selected_loopback_address(self):
        with socket.socket(socket.AF_INET) as listener:
            listener.bind(('0.0.0.0', 0))
            listener.listen()
            with self.assertRaises(dev.Refusal) as error:
                with dev.free_ports({'database': listener.getsockname()[1]}):
                    pass
            self.assertEqual(error.exception.code, 'port_unavailable')

    def test_ipv6_only_listener_does_not_block_ipv4_publication(self):
        with socket.socket(socket.AF_INET6) as listener:
            listener.setsockopt(socket.IPPROTO_IPV6, socket.IPV6_V6ONLY, 1)
            listener.bind(('::1', 0))
            listener.listen()
            with dev.free_ports({'database': listener.getsockname()[1]}):
                pass
