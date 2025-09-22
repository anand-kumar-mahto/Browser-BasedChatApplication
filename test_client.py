"""
Unit tests for the chat client
"""
import unittest
import json
from client import handle_message, handle_legacy_message

class TestClient(unittest.TestCase):
    
    def test_handle_message_chat(self):
        """Test handling of chat messages"""
        message = {
            'sender': 'test_user',
            'content': 'Hello, World!',
            'type': 'chat',
            'timestamp': '2023-01-01T00:00:00'
        }
        
        # This test primarily ensures no exceptions are raised
        # In a real test, we would mock the UI components
        try:
            handle_message(message)
            success = True
        except Exception:
            success = False
            
        self.assertTrue(success)
        
    def test_handle_message_notification(self):
        """Test handling of notification messages"""
        message = {
            'sender': 'CHATBOT',
            'content': 'User joined the chat',
            'type': 'notification',
            'timestamp': '2023-01-01T00:00:00'
        }
        
        try:
            handle_message(message)
            success = True
        except Exception:
            success = False
            
        self.assertTrue(success)
        
    def test_handle_message_error(self):
        """Test handling of error messages"""
        message = {
            'sender': 'CHATBOT',
            'content': 'Username already taken',
            'type': 'error',
            'timestamp': '2023-01-01T00:00:00'
        }
        
        try:
            handle_message(message)
            success = True
        except Exception:
            success = False
            
        self.assertTrue(success)
        
    def test_handle_legacy_message(self):
        """Test handling of legacy message format"""
        message_data = "test_user~Hello, World!"
        
        try:
            handle_legacy_message(message_data)
            success = True
        except Exception:
            success = False
            
        self.assertTrue(success)
        
    def test_handle_legacy_message_no_delimiter(self):
        """Test handling of legacy message without delimiter"""
        message_data = "Server message without delimiter"
        
        try:
            handle_legacy_message(message_data)
            success = True
        except Exception:
            success = False
            
        self.assertTrue(success)

if __name__ == '__main__':
    unittest.main()