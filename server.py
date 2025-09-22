import socket
import threading
import json
import logging
from datetime import datetime
import base64
import os
from config import SERVER_HOST, SERVER_PORT, MAX_CONNECTIONS, MESSAGE_BUFFER_SIZE, LOG_LEVEL, LOG_FORMAT, LOG_FILE

# Configure logging
logging.basicConfig(
    level=getattr(logging, LOG_LEVEL),
    format=LOG_FORMAT,
    handlers=[
        logging.FileHandler(LOG_FILE),
        logging.StreamHandler()
    ]
)

# Server configuration
HOST = SERVER_HOST
PORT = SERVER_PORT
LIMIT = MAX_CONNECTIONS

# Store active clients: {client_socket: {'username': str, 'address': tuple}}
active_clients = {}
clients_lock = threading.Lock()

def create_message(sender, content, message_type='chat'):
    """Create a standardized message format"""
    return {
        'sender': sender,
        'content': content,
        'type': message_type,
        'timestamp': datetime.now().isoformat()
    }

def send_message_to_client(client, message):
    """Send a message to a specific client"""
    try:
        message_json = json.dumps(message)
        client.sendall(message_json.encode('utf-8'))
        return True
    except Exception as e:
        logging.error(f"Failed to send message to client: {e}")
        return False

def broadcast_message(message, exclude_client=None):
    """Broadcast a message to all connected clients"""
    with clients_lock:
        disconnected_clients = []
        for client in active_clients:
            if client != exclude_client:
                if not send_message_to_client(client, message):
                    disconnected_clients.append(client)
        
        # Remove disconnected clients
        for client in disconnected_clients:
            handle_client_disconnection(client)

def handle_client_disconnection(client):
    """Handle client disconnection gracefully"""
    if client in active_clients:
        username = active_clients[client]['username']
        address = active_clients[client]['address']
        del active_clients[client]
        
        logging.info(f"Client {username} ({address}) disconnected")
        
        # Notify other clients
        disconnect_message = create_message(
            'CHATBOT', 
            f'{username} left the chat', 
            'notification'
        )
        broadcast_message(disconnect_message)
        
        # Close the socket
        try:
            client.close()
        except Exception as e:
            logging.error(f"Error closing client socket: {e}")

def listen_from_message(client):
    """Listen for messages from a client"""
    username = active_clients[client]['username']
    
    while True:
        try:
            message_data = client.recv(MESSAGE_BUFFER_SIZE).decode('utf-8')
            if message_data:
                try:
                    # Try to parse as JSON (for image messages)
                    message = json.loads(message_data)
                    if isinstance(message, dict) and message.get('type') == 'image':
                        # Handle image message
                        image_message = {
                            'sender': username,
                            'type': 'image',
                            'filename': message.get('filename'),
                            'data': message.get('data'),
                            'size': message.get('size'),
                            'timestamp': datetime.now().isoformat()
                        }
                        logging.info(f"Image message from {username}: {message.get('filename')} (size: {len(message.get('data', ''))} chars)")
                        broadcast_message(image_message, exclude_client=client)
                    else:
                        # Handle other JSON messages
                        message['sender'] = username
                        if 'timestamp' not in message:
                            message['timestamp'] = datetime.now().isoformat()
                        logging.info(f"JSON message from {username}: {message}")
                        broadcast_message(message, exclude_client=client)
                except json.JSONDecodeError:
                    # Handle text messages
                    message_type = 'file' if '[FILE]' in message_data or '[IMAGE]' in message_data else 'chat'
                    message = create_message(username, message_data, message_type)
                    logging.info(f"Message from {username}: {message_data}")
                    broadcast_message(message, exclude_client=client)
            else:
                # Client disconnected
                logging.info(f"Client {username} sent empty message")
                break
        except ConnectionResetError:
            logging.info(f"Client {username} forcibly disconnected")
            break
        except Exception as e:
            logging.error(f"Error receiving message from {username}: {e}")
            break
    
    # Handle disconnection
    handle_client_disconnection(client)

def client_handler(client, address):
    """Handle a new client connection"""
    logging.info(f"New connection from {address}")
    
    # Request username
    while True:
        try:
            username_data = client.recv(MESSAGE_BUFFER_SIZE).decode('utf-8')
            if username_data:
                username = username_data.strip()
                if username:
                    # Check if username is already taken
                    with clients_lock:
                        usernames = [client_info['username'] for client_info in active_clients.values()]
                        if username in usernames:
                            error_message = create_message(
                                'CHATBOT', 
                                'Username already taken. Please choose another one.', 
                                'error'
                            )
                            send_message_to_client(client, error_message)
                            continue
                        
                        # Add client to active clients
                        active_clients[client] = {
                            'username': username,
                            'address': address
                        }
                    
                    # Notify all clients about new user
                    join_message = create_message(
                        'CHATBOT', 
                        f'{username} joined the chat', 
                        'notification'
                    )
                    broadcast_message(join_message)
                    
                    # Send welcome message to the new client
                    welcome_message = create_message(
                        'CHATBOT', 
                        f'Welcome to the chat, {username}!', 
                        'notification'
                    )
                    send_message_to_client(client, welcome_message)
                    
                    logging.info(f"Client {username} ({address}) connected successfully")
                    break
                else:
                    error_message = create_message(
                        'CHATBOT', 
                        'Username cannot be empty', 
                        'error'
                    )
                    send_message_to_client(client, error_message)
            else:
                # Client disconnected during username entry
                logging.info(f"Client from {address} disconnected during username entry")
                return
        except Exception as e:
            logging.error(f"Error during username entry from {address}: {e}")
            return
    
    # Start listening for messages
    listen_from_message(client)

def main():
    """Main server function"""
    server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    
    try:
        server.bind((HOST, PORT))
        server.listen(LIMIT)
        logging.info(f"Server running on {HOST}:{PORT}")
        logging.info(f"Maximum concurrent connections: {LIMIT}")
    except Exception as e:
        logging.error(f"Failed to start server on {HOST}:{PORT} - {e}")
        return

    try:
        while True:
            client, address = server.accept()
            logging.info(f"Accepted connection from {address}")
            
            # Handle each client in a separate thread
            client_thread = threading.Thread(
                target=client_handler, 
                args=(client, address)
            )
            client_thread.daemon = True  # Thread will close when main program exits
            client_thread.start()
    except KeyboardInterrupt:
        logging.info("Server shutting down...")
    except Exception as e:
        logging.error(f"Server error: {e}")
    finally:
        server.close()
        logging.info("Server closed")

if __name__ == '__main__':
    main()