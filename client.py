import socket
import threading
import json
import tkinter as tk
from tkinter import scrolledtext, messagebox, filedialog
from ttkthemes import ThemedStyle
import emoji
from datetime import datetime
import logging
import os
from PIL import Image, ImageTk
import io
import base64
import tkinter.messagebox as tkmsg
from config import CLIENT_HOST, CLIENT_PORT, MESSAGE_BUFFER_SIZE, COLORS, FONTS, WINDOW_WIDTH, WINDOW_HEIGHT

# Client configuration
HOST = CLIENT_HOST
PORT = CLIENT_PORT

# Color scheme
BASE_COLOR = COLORS['BASE']
WHITE = COLORS['WHITE']
PRIMARY_COLOR = COLORS['PRIMARY']
SECONDARY_COLOR = COLORS['SECONDARY']
THIRD_COLOR = COLORS['THIRD']
USER_MESSAGE_COLOR = COLORS['USER_MESSAGE']
NOTIFICATION_COLOR = COLORS['NOTIFICATION']
ERROR_COLOR = COLORS['ERROR']

# Font configuration
FONT = FONTS['DEFAULT']
BUTTON_FONT = FONTS['BUTTON']
SMALL_FONT = FONTS['SMALL']

# Global variables
client = None
username = None
connected = False
uploaded_files = {}  # Store file info for preview
image_previews = {}  # Store image previews
image_references = []  # Keep references to prevent garbage collection

def add_message(message, tag=None, image=None):
    """Add a message to the message box with optional styling and image"""
    message_box.config(state=tk.NORMAL)
    timestamp = datetime.now().strftime("%H:%M:%S")
    
    if tag == 'user_message':
        formatted_message = f"[{timestamp}] You: {message}\n"
        message_box.insert(tk.END, formatted_message, (tag,))
    elif tag == 'notification':
        formatted_message = f"[{timestamp}] [NOTIFICATION] {message}\n"
        message_box.insert(tk.END, formatted_message, (tag,))
    elif tag == 'error':
        formatted_message = f"[{timestamp}] [ERROR] {message}\n"
        message_box.insert(tk.END, formatted_message, (tag,))
    elif tag == 'file':
        # Special handling for file messages
        formatted_message = f"[{timestamp}] {message}\n"
        message_box.insert(tk.END, formatted_message, (tag,))
        # If it's an image, display the preview
        if image:
            message_box.image_create(tk.END, image=image)
            image_references.append(image)  # Keep reference to prevent garbage collection
            message_box.insert(tk.END, "\n")
    else:
        # For messages from other users
        formatted_message = f"[{timestamp}] {message}\n"
        message_box.insert(tk.END, formatted_message)
        # If it's an image, display the preview
        if image:
            message_box.image_create(tk.END, image=image)
            image_references.append(image)  # Keep reference to prevent garbage collection
            message_box.insert(tk.END, "\n")
    
    message_box.config(state=tk.DISABLED)
    message_box.see(tk.END)

def connect():
    """Connect to the server"""
    global client, username, connected
    
    if connected:
        messagebox.showwarning("Warning", "Already connected to server")
        return
    
    username_input = username_textbox.get().strip()
    if not username_input:
        messagebox.showerror("Error", "Username should not be empty")
        return
    
    username = username_input
    
    try:
        client = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        client.connect((HOST, PORT))
        connected = True
        add_message("Successfully connected to the server", 'notification')
        
        # Send username to server
        client.sendall(username.encode())
        
        # Start listening for messages
        threading.Thread(target=listen_for_messages, args=(client,), daemon=True).start()
        
        # Disable username input
        username_textbox.config(state=tk.DISABLED)
        username_button.config(state=tk.DISABLED)
        message_textbox.config(state=tk.NORMAL)
        message_button.config(state=tk.NORMAL)
        file_button.config(state=tk.NORMAL)
        
    except Exception as e:
        messagebox.showerror("Error", f"Unable to connect to server {HOST}:{PORT}\n{e}")
        connected = False

def disconnect():
    """Disconnect from the server"""
    global client, connected
    
    if not connected:
        return
    
    try:
        if client:
            client.close()
    except Exception as e:
        logging.error(f"Error closing client socket: {e}")
    finally:
        connected = False
        client = None
        
        # Update UI
        username_textbox.config(state=tk.NORMAL)
        username_button.config(state=tk.NORMAL)
        message_textbox.config(state=tk.DISABLED)
        message_button.config(state=tk.DISABLED)
        file_button.config(state=tk.DISABLED)
        
        add_message("Disconnected from server", 'notification')

def send_message():
    """Send a message to the server"""
    global client, connected
    
    if not connected or not client:
        messagebox.showerror("Error", "Not connected to server")
        return
    
    message = message_textbox.get().strip()
    if not message:
        messagebox.showerror("Error", "Message should not be empty")
        return
    
    try:
        # Send message to server
        client.sendall(emoji.demojize(message).encode())
        add_message(message, 'user_message')
        message_textbox.delete(0, tk.END)
    except Exception as e:
        messagebox.showerror("Error", f"Failed to send message: {e}")
        disconnect()

def is_image_file(file_path):
    """Check if a file is an image based on its extension"""
    image_extensions = ['.jpg', '.jpeg', '.png', '.gif', '.bmp', '.tiff', '.webp']
    _, ext = os.path.splitext(file_path.lower())
    return ext in image_extensions

def resize_image_for_preview(image_path, max_width=200, max_height=200):
    """Resize an image for preview display"""
    try:
        img = Image.open(image_path)
        img.thumbnail((max_width, max_height), Image.Resampling.LANCZOS)
        return ImageTk.PhotoImage(img)
    except Exception as e:
        logging.error(f"Error resizing image: {e}")
        return None

def encode_image_for_transfer(image_path):
    """Encode an image as base64 for transfer"""
    try:
        with open(image_path, "rb") as image_file:
            # Read and encode the image
            image_data = image_file.read()
            # Limit the size to prevent huge data transfers
            if len(image_data) > 500000:  # 500KB limit
                # Resize image to reduce size
                img = Image.open(image_path)
                img.thumbnail((800, 600), Image.Resampling.LANCZOS)
                buffer = io.BytesIO()
                img.save(buffer, format=img.format or 'JPEG', quality=85)
                encoded_string = base64.b64encode(buffer.getvalue()).decode('utf-8')
            else:
                encoded_string = base64.b64encode(image_data).decode('utf-8')
            return encoded_string
    except Exception as e:
        logging.error(f"Error encoding image: {e}")
        return None

def decode_image_from_transfer(image_data):
    """Decode base64 image data for display"""
    try:
        image_data = base64.b64decode(image_data)
        image = Image.open(io.BytesIO(image_data))
        image.thumbnail((200, 200), Image.Resampling.LANCZOS)
        photo = ImageTk.PhotoImage(image)
        return photo
    except Exception as e:
        logging.error(f"Error decoding image: {e}")
        return None

def upload_file():
    """Upload a file and show preview"""
    global client, connected
    
    if not connected or not client:
        messagebox.showerror("Error", "Not connected to server")
        return
    
    file_path = filedialog.askopenfilename()
    if file_path:
        try:
            # Get file information
            file_name = os.path.basename(file_path)
            file_size = os.path.getsize(file_path)
            
            # Format file size
            if file_size < 1024:
                size_str = f"{file_size} bytes"
            elif file_size < 1024 * 1024:
                size_str = f"{file_size/1024:.1f} KB"
            else:
                size_str = f"{file_size/(1024*1024):.1f} MB"
            
            # Check if it's an image file
            if is_image_file(file_path):
                # Create image preview for sender
                preview_image = resize_image_for_preview(file_path)
                if preview_image:
                    # Show image preview in chat for sender
                    preview_message = f"[IMAGE] {file_name} ({size_str})"
                    add_message(f"You sent: {preview_message}", 'file', preview_image)
                    
                    # Encode image for transfer (with size limit)
                    encoded_image = encode_image_for_transfer(file_path)
                    if encoded_image:
                        # Send image data to server
                        message = {
                            "type": "image",
                            "filename": file_name,
                            "data": encoded_image,
                            "size": size_str
                        }
                        message_json = json.dumps(message)
                        client.sendall(message_json.encode('utf-8'))
                    else:
                        messagebox.showerror("Error", "Failed to encode image for transfer")
                else:
                    messagebox.showerror("Error", "Failed to create image preview")
            else:
                # Handle non-image files
                preview_message = f"[FILE] {file_name} ({size_str})"
                add_message(f"You sent: {preview_message}", 'file')
                
                # Send file notification to server
                message = f"[FILE] {file_name} ({size_str})"
                client.sendall(emoji.demojize(message).encode())
            
            # Store file info for potential future use
            file_id = len(uploaded_files) + 1
            uploaded_files[file_id] = {
                'name': file_name,
                'path': file_path,
                'size': file_size,
                'is_image': is_image_file(file_path)
            }
            
        except Exception as e:
            messagebox.showerror("Error", f"Failed to process file: {e}")

def listen_for_messages(client_socket):
    """Listen for messages from the server"""
    while True:
        try:
            message_data = client_socket.recv(MESSAGE_BUFFER_SIZE).decode('utf-8')
            if message_data:
                try:
                    # Try to parse as JSON
                    message = json.loads(message_data)
                    handle_message(message)
                except json.JSONDecodeError:
                    # Handle legacy format
                    handle_legacy_message(message_data)
            else:
                # Server closed connection
                add_message("Connection to server lost", 'error')
                disconnect()
                break
        except Exception as e:
            if connected:  # Only show error if we were intentionally connected
                add_message(f"Error receiving message: {e}", 'error')
                disconnect()
            break

def handle_message(message):
    """Handle a JSON message from the server"""
    sender = message.get('sender', 'UNKNOWN')
    content = message.get('content', '')
    message_type = message.get('type', 'chat')
    timestamp = message.get('timestamp', '')
    
    # Convert emoji codes back to emojis
    content = emoji.emojize(content)
    
    if message_type == 'error':
        add_message(content, 'error')
        if 'Username already taken' in content:
            disconnect()
    elif message_type == 'notification':
        add_message(content, 'notification')
    elif message_type == 'file':
        # Special handling for file messages
        formatted_message = f"{sender}: {content}"
        add_message(formatted_message, 'file')
    elif message_type == 'image':
        # Handle image messages
        filename = message.get('filename', 'Unknown image')
        image_data = message.get('data', '')
        size = message.get('size', 'Unknown size')
        
        # Decode and display image
        preview_image = decode_image_from_transfer(image_data)
        formatted_message = f"{sender}: [IMAGE] {filename} ({size})"
        if preview_image:
            add_message(formatted_message, 'file', preview_image)
        else:
            add_message(formatted_message, 'file')
    else:
        # Regular chat message
        if sender == 'CHATBOT':
            add_message(content, 'notification')
        else:
            formatted_message = f"{sender}: {content}"
            add_message(formatted_message)

def handle_legacy_message(message_data):
    """Handle legacy message format for backward compatibility"""
    if '~' in message_data:
        parts = message_data.split('~', 1)  # Split only on first occurrence
        if len(parts) == 2:
            sender, content = parts
            # Check if it's a file message
            if '[FILE]' in content or '[IMAGE]' in content:
                formatted_message = f"{sender}: {emoji.emojize(content)}"
                add_message(formatted_message, 'file')
            else:
                formatted_message = f"{sender}: {emoji.emojize(content)}"
                add_message(formatted_message)
        else:
            add_message(f"[SERVER] {message_data}", 'notification')
    else:
        add_message(f"[SERVER] {message_data}", 'notification')

def on_closing():
    """Handle window closing event"""
    disconnect()
    root.destroy()

def on_enter_key(event):
    """Handle Enter key press in message textbox"""
    send_message()
    return "break"  # Prevents adding a newline

# Create main window
root = tk.Tk()
root.geometry(f"{WINDOW_WIDTH}x{WINDOW_HEIGHT}")
root.title('Enhanced Chat Application')
root.resizable(False, False)
root.protocol("WM_DELETE_WINDOW", on_closing)

# Apply theme
style = ThemedStyle(root)
style.set_theme("arc")
root.configure(bg=BASE_COLOR)

# Configure grid weights
root.grid_rowconfigure(0, weight=1)
root.grid_rowconfigure(1, weight=4)
root.grid_rowconfigure(2, weight=1)
root.grid_columnconfigure(0, weight=1)

# Username frame
username_frame = tk.Frame(root, bg=BASE_COLOR)
username_frame.grid(row=0, column=0, sticky="ew", padx=10, pady=10)

username_label = tk.Label(username_frame, text="Username:", font=FONT, bg=BASE_COLOR, fg=PRIMARY_COLOR)
username_label.pack(side=tk.LEFT, padx=(0, 10))

username_textbox = tk.Entry(username_frame, font=FONT, bg=WHITE, fg="#223377", width=20)
username_textbox.pack(side=tk.LEFT, padx=(0, 10))

username_button = tk.Button(username_frame, font=BUTTON_FONT, bg=PRIMARY_COLOR, fg=WHITE, command=connect, text="Connect",
                            borderwidth=2)
username_button.pack(side=tk.LEFT, padx=(0, 10))

disconnect_button = tk.Button(username_frame, font=BUTTON_FONT, bg=ERROR_COLOR, fg=WHITE, command=disconnect, text="Disconnect",
                              borderwidth=2)
disconnect_button.pack(side=tk.LEFT)

# Message display frame
middle_frame = tk.Frame(root, bg=SECONDARY_COLOR)
middle_frame.grid(row=1, column=0, sticky="nsew", padx=10)

message_box = scrolledtext.ScrolledText(middle_frame, font=SMALL_FONT, bg=WHITE, fg="#333333", width=67, height=26.5)
message_box.config(state=tk.DISABLED)
message_box.pack(side=tk.TOP, fill=tk.BOTH, expand=True)

# Configure message tags for styling
message_box.tag_config('user_message', foreground=USER_MESSAGE_COLOR, font=FONTS['MESSAGE'])
message_box.tag_config('notification', foreground=NOTIFICATION_COLOR, font=FONTS['NOTIFICATION'])
message_box.tag_config('error', foreground=ERROR_COLOR, font=FONTS['MESSAGE'])
message_box.tag_config('file', foreground='#9C27B0', font=FONTS['MESSAGE'])  # Purple color for file messages

# Message input frame
bottom_frame = tk.Frame(root, bg=BASE_COLOR)
bottom_frame.grid(row=2, column=0, sticky="ew", padx=10, pady=10)

message_label = tk.Label(bottom_frame, text="Message:", font=FONT, bg=BASE_COLOR, fg=PRIMARY_COLOR)
message_label.pack(side=tk.LEFT, padx=(0, 10))

message_textbox = tk.Entry(bottom_frame, font=FONT, bg=WHITE, fg="#556b2f", width=35, state=tk.DISABLED)
message_textbox.pack(side=tk.LEFT, padx=(0, 10))
message_textbox.bind("<Return>", on_enter_key)  # Bind Enter key to send message

message_button = tk.Button(bottom_frame, font=BUTTON_FONT, bg=PRIMARY_COLOR, fg=WHITE, command=send_message, text="Send",
                           borderwidth=2, state=tk.DISABLED)
message_button.pack(side=tk.LEFT, padx=(0, 10))

file_button = tk.Button(bottom_frame, font=BUTTON_FONT, bg=PRIMARY_COLOR, fg=WHITE, command=upload_file, text="Upload File",
                        borderwidth=2, state=tk.DISABLED)
file_button.pack(side=tk.LEFT)

# Display welcome message
add_message("Welcome to the Enhanced Chat Application!", 'notification')
add_message("Enter your username and click 'Connect' to join the chat.", 'notification')

def main():
    root.mainloop()

if __name__ == '__main__':
    main()