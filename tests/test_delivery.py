import tempfile
import unittest
from pathlib import Path

from fastapi.testclient import TestClient

from main import app
from storage import message_queue, queue_file
from ws.connections import connections


class DeliveryTests(unittest.TestCase):
    def setUp(self):
        self.directory = tempfile.TemporaryDirectory()
        self.original_file = queue_file.QUEUE_FILE
        self.original_queue = message_queue.pending_messages
        self.original_connections = connections.copy()
        queue_file.QUEUE_FILE = Path(self.directory.name) / "queue.json"
        message_queue.pending_messages = {}
        connections.clear()
        self.client = TestClient(app)
        self.client.__enter__()
        self.packet = {
            "type": "send", "id": "msg-1",
            "recipient_id": "bob", "payload": "Hello",
        }

    def tearDown(self):
        try:
            self.client.__exit__(None, None, None)
        finally:
            queue_file.QUEUE_FILE = self.original_file
            message_queue.pending_messages = self.original_queue
            connections.clear()
            connections.update(self.original_connections)
            self.directory.cleanup()

    def test_http_and_demo_page(self):
        self.assertEqual(self.client.get("/health").json(), {"status": "healthy"})
        self.assertEqual(self.client.get("/ready").json(), {"status": "ready"})
        response = self.client.get("/missing")
        self.assertEqual(response.status_code, 404)
        self.assertEqual(response.json(), {"message": "Not Found"})
        self.assertIn("/ws?user_id=bob", self.client.get("/ws-test").text)

    def test_validation_and_dispatch(self):
        with self.client.websocket_connect("/ws?user_id=alice") as alice:
            for raw, expected in [
                ("{", "Invalid JSON format"),
                ("[]", "Message must be a JSON object"),
                ('{"type": []}', "Unknown message type"),
                ('{"type": "ping"}', "pong"),
                ('{"type": "echo", "payload": "hello"}', "Echo: hello"),
                ('{"type": "send"}', "recipient_id must be a non-empty string"),
            ]:
                with self.subTest(raw=raw):
                    alice.send_text(raw)
                    self.assertEqual(alice.receive_text(), expected)

    def test_online_delivery_does_not_write_queue(self):
        with self.client.websocket_connect("/ws?user_id=bob") as bob:
            with self.client.websocket_connect("/ws?user_id=alice") as alice:
                alice.send_json(self.packet)
                self.assertEqual(bob.receive_json(), self.packet)
                self.assertEqual(alice.receive_text(), "Message sent to connection")
                self.assertFalse(queue_file.QUEUE_FILE.exists())
        self.assertEqual(connections, {})

    def test_offline_replay_ack_and_restore(self):
        with self.client.websocket_connect("/ws?user_id=alice") as alice:
            alice.send_json(self.packet)
            self.assertEqual(alice.receive_text(), "Message queued")
        message_queue.pending_messages = queue_file.load_queue()
        with self.client.websocket_connect("/ws?user_id=bob") as bob:
            self.assertEqual(bob.receive_json(), self.packet)
        self.assertEqual(message_queue.get_messages("bob"), [self.packet])
        with self.client.websocket_connect("/ws?user_id=bob") as bob:
            self.assertEqual(bob.receive_json(), self.packet)
            bob.send_json({"type": "ack", "id": "msg-1"})
            self.assertEqual(bob.receive_text(), "Message removed from queue")
        message_queue.pending_messages = queue_file.load_queue()
        self.assertEqual(message_queue.get_messages("bob"), [])
        with self.client.websocket_connect("/ws?user_id=bob") as bob:
            bob.send_json({"type": "ping"})
            self.assertEqual(bob.receive_text(), "pong")

    def test_ack_only_removes_from_current_users_queue(self):
        message_queue.add_message("bob", self.packet)
        with self.client.websocket_connect("/ws?user_id=alice") as alice:
            alice.send_json({"type": "ack", "id": "msg-1", "recipient_id": "bob"})
            self.assertEqual(alice.receive_text(), "Message not in queue")
        self.assertEqual(message_queue.get_messages("bob"), [self.packet])


if __name__ == "__main__":
    unittest.main()
