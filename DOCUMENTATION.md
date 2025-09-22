# Enhanced Chat Application - Technical Documentation

## Table of Contents
1. [Overview](#overview)
2. [Architecture](#architecture)
3. [Components](#components)
4. [Message Protocol](#message-protocol)
5. [Configuration](#configuration)
6. [Testing](#testing)
7. [Deployment](#deployment)
8. [Troubleshooting](#troubleshooting)

## Overview

The Enhanced Chat Application is a client-server chat system built with Python. It provides real-time messaging capabilities with an improved user interface and robust error handling.

### Key Features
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

## Architecture

```
┌─────────────────┐         ┌─────────────────┐
│   Chat Client   │◄────────┤   Chat Server   │
│                 │         │                 │
│  GUI Interface  │         │  Message Router │
│  Message Queue  │         │  Client Manager │
│  Connection Mgr │         │  Error Handler  │
└─────────────────┘         └─────────────────┘
```

### Communication Flow
1. Client connects to server with username
2. Server validates username and adds client to active clients list
3. Server broadcasts join notification to all clients
4. Clients send messages to server
5. Server broadcasts messages to all connected clients
6. Clients display received messages

## Components

### Server (`server.py`)
The server component handles all network communication and message routing.

#### Key Functions
- `create_message()`: Creates standardized JSON messages
- `send_message_to_client()`: Sends a message to a specific client
- `broadcast_message()`: Sends a message to all connected clients
- `handle_client_disconnection()`: Manages client disconnections
- `listen_from_message()`: Listens for messages from a client
- `client_handler()`: Handles new client connections

#### Threading Model
The server uses a multi-threaded approach:
- Main thread: Accepts new connections
- Client threads: Handle individual client communication
- Message broadcasting: Thread-safe operations using locks

### Client (`client.py`)
The client component provides the graphical interface and user interaction.

#### Key Functions
- `add_message()`: Displays messages in the UI
- `connect()`: Establishes connection to the server
- `disconnect()`: Properly disconnects from the server
- `send_message()`: Sends messages to the server
- `upload_file()`: Simulates file uploads
- `listen_for_messages()`: Listens for messages from the server
- `handle_message()`: Processes JSON messages from the server
- `handle_legacy_message()`: Processes legacy message format

#### UI Components
- Username input and connection controls
- Message display area with scrolling
- Message input field with send button
- File upload simulation button
- Disconnect button

### Configuration (`config.py`)
Centralized configuration management for easy customization.

#### Configuration Options
- Network settings (host, port, max connections)
- Message buffer sizes
- Logging configuration
- UI dimensions and colors
- Font settings

## Message Protocol

The application uses a JSON-based message protocol for reliable communication.

### Message Structure
```json
{
  "sender": "string",
  "content": "string",
  "type": "chat|notification|error",
  "timestamp": "ISO 8601 timestamp"
}
```

### Message Types
1. **Chat Messages** (`type: "chat"`): Regular user messages
2. **Notifications** (`type: "notification"`): System notifications (user joined/left)
3. **Errors** (`type: "error"`): Error messages from the server

### Legacy Support
The client maintains backward compatibility with the original `sender~message` format.

## Configuration

### Environment Variables
The application can be configured using environment variables:

| Variable | Description | Default |
|----------|-------------|---------|
| `CHAT_SERVER_HOST` | Server host | `127.0.0.1` |
| `CHAT_SERVER_PORT` | Server port | `1489` |
| `CHAT_MAX_CONNECTIONS` | Maximum connections | `10` |
| `CHAT_CLIENT_HOST` | Client connection host | `127.0.0.1` |
| `CHAT_CLIENT_PORT` | Client connection port | `1489` |
| `CHAT_LOG_LEVEL` | Logging level | `INFO` |

### Configuration File (`config.py`)
All configuration options are centralized in `config.py` for easy modification.

## Testing

### Unit Tests
Unit tests are provided for both server and client components:

#### Server Tests (`test_server.py`)
- Message creation functions
- Message type validation

#### Client Tests (`test_client.py`)
- Message handling functions
- Legacy message compatibility

### Running Tests
```bash
python -m unittest test_server.py
python -m unittest test_client.py
```

## Deployment

### System Requirements
- Python 3.6 or higher
- Required Python packages:
  - `ttkthemes`
  - `emoji`

### Installation
```bash
pip install ttkthemes emoji
```

### Starting the Application
1. Start the server:
   ```bash
   python server.py
   ```

2. Start client(s):
   ```bash
   python client.py
   ```

### Multiple Client Testing
To test with multiple clients on the same machine:
1. Start the server
2. Run multiple instances of the client
3. Connect each client with a unique username

## Troubleshooting

### Common Issues

#### Unable to Connect to Server
- Ensure the server is running
- Check network configuration in `config.py`
- Verify firewall settings

#### Username Already Taken
- Choose a different username
- Wait for the server to detect disconnected clients

#### Messages Not Displaying
- Check network connectivity
- Verify message format in server logs

### Logging
Both server and client maintain log files:
- Server: `server.log`
- Client: `chat_app.log` (if logging is configured)

### Error Messages
- **"Username already taken"**: Choose a different username
- **"Unable to connect to server"**: Check server status and network settings
- **"Connection to server lost"**: Server may have shut down or network issue occurred

## Future Enhancements

### Planned Features
1. Message persistence (database storage)
2. End-to-end encryption
3. Private messaging
4. User presence indicators
5. Message history retrieval
6. Rich text support
7. Image sharing
8. Voice messaging

### Architecture Improvements
1. Database integration for user accounts
2. REST API for web-based clients
3. Mobile application development
4. Load balancing for multiple servers
5. Message queuing for reliability

## Contributing

### Development Setup
1. Fork the repository
2. Create a feature branch
3. Implement changes
4. Add tests for new functionality
5. Submit a pull request

### Code Standards
- Follow PEP 8 style guidelines
- Write docstrings for all functions
- Include unit tests for new features
- Maintain backward compatibility when possible

## License

This project is licensed under the MIT License - see the LICENSE file for details.