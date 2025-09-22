# Enhanced Browser-Based Chat Application

An enhanced client-server chat application built with Python and Tkinter for the GUI.

## Features
- Real-time messaging between multiple clients
- Graphical user interface with themed widgets
- Username authentication with duplicate checking
- Message broadcasting to all connected clients
- File upload simulation
- Proper disconnection handling
- JSON-based message protocol
- Enhanced UI/UX with better styling
- Logging for both server and client
- Configuration file for easy customization

## Requirements
- Python 3.x
- Required packages:
  - `ttkthemes`
  - `emoji`

## Installation
```bash
pip install ttkthemes emoji
```

## Usage
1. Start the server:
   ```bash
   python server.py
   ```

2. Run the client application:
   ```bash
   python client.py
   ```

3. In the client GUI:
   - Enter a username and click "Connect"
   - Type messages in the input field and click "Send" or press Enter
   - Use "Upload File" button to simulate file sharing
   - Click "Disconnect" to properly disconnect from the server

## Architecture
- **Server**: Handles multiple client connections using threading with proper error handling and logging
- **Client**: GUI application with enhanced message sending/receiving capabilities and improved UI
- **Config**: Centralized configuration file for easy customization

## Network Configuration
- Host: `127.0.0.1` (localhost)
- Port: `1489`
- Maximum concurrent connections: 10

## Files
- `server.py`: Server-side implementation with enhanced error handling and logging
- `client.py`: Client-side GUI implementation with improved UI/UX
- `config.py`: Configuration file for easy customization
- `README.md`: This file

## Message Protocol
The application uses a JSON-based message protocol:
```json
{
  "sender": "username or CHATBOT",
  "content": "message content",
  "type": "chat|notification|error",
  "timestamp": "ISO formatted timestamp"
}
```

## How It Works
1. The server listens for incoming client connections
2. Each client connects with a unique username
3. Messages are broadcast to all connected clients in JSON format
4. The GUI provides a user-friendly interface for messaging with proper styling
5. Proper disconnection handling ensures clean resource cleanup

## Enhancements
- **Server Enhancements**:
  - Proper error handling and logging
  - Graceful client disconnection management
  - Duplicate username detection
  - JSON-based message protocol
  - Configuration file support

- **Client Enhancements**:
  - Improved UI/UX with better styling and layout
  - Proper connection/disconnection handling
  - Timestamps on messages
  - Enhanced message formatting
  - Enter key support for sending messages
  - Configuration file support

## Environment Variables
The application supports the following environment variables:
- `CHAT_SERVER_HOST`: Server host (default: 127.0.0.1)
- `CHAT_SERVER_PORT`: Server port (default: 1489)
- `CHAT_MAX_CONNECTIONS`: Maximum connections (default: 10)
- `CHAT_CLIENT_HOST`: Client connection host (default: 127.0.0.1)
- `CHAT_CLIENT_PORT`: Client connection port (default: 1489)
- `CHAT_LOG_LEVEL`: Logging level (default: INFO)

## Limitations
- Messages are not persisted
- No encryption for message transmission
- File sharing is simulated only