"""
Unit tests for the chat server
"""
import unittest
import json
import threading
import time
import socket
from server import create_message, send_message_to_client, broadcast_message

class TestServer(unittest.TestCase):
    
    def test_create_message(self):
        """Test message creation"""
        message = create_message("test_user", "Hello, World!", "chat")
        
        self.assertEqual(message['sender'], "test_user")
        self.assertEqual(message['content'], "Hello, World!")
        self.assertEqual(message['type'], "chat")
        self.assertIn('timestamp', message)
        
    def test_create_message_notification(self):
        """Test notification message creation"""
        message = create_message("CHATBOT", "User joined", "notification")
        
        self.assertEqual(message['sender'], "CHATBOT")
        self.assertEqual(message['content'], "User joined")
        self.assertEqual(message['type'], "notification")
        
    def test_create_message_error(self):
        """Test error message creation"""
        message = create_message("CHATBOT", "Error occurred", "error")
        
        self.assertEqual(message['sender'], "CHATBOT")
        self.assertEqual(message['content'], "Error occurred")
        self.assertEqual(message['type'], "error")

if __name__ == '__main__':
    unittest.main()