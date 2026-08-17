import socket
import time

HOST = "127.0.0.1"
PORT = 65432

with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
    print(f"Connecting to server at {(HOST, PORT)}...")
    s.connect((HOST, PORT))
    
    # Send a series of messages to verify the echo functionality
    messages = [b"Hello, Echo Server!", b"Testing non-blocking I/O.", b"Goodbye!"]
    
    for message in messages:
        print(f"Sending: {message!r}")
        s.sendall(message)
        
        # Read the server response
        data = s.recv(1024)
        print(f"Received echo back: {data!r}")
        time.sleep(1) # Wait a brief moment before sending the next payload

print("Connection closed.")