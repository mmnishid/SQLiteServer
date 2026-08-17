import selectors
import socket

sel = selectors.DefaultSelector()

def accept_wrapper(sock:socket):
    """Accepts an incoming connection from a client."""
    conn, addr = sock.accept()
    print(f"Accepted connection from {addr}")
    
    # Set the new client socket to non-blocking mode
    conn.setblocking(False)
    
    # Register the client socket with the selector to watch for read events
    # We pass the client's socket as the data payload to retrieve during events
    sel.register(conn, selectors.EVENT_READ, data=conn)

def service_connection(key, mask:int):
    """Handles readable events from an already connected client."""
    sock = key.data
    
    if mask & selectors.EVENT_READ:
        try:
            # Receive data up to 1024 bytes
            recv_data = sock.recv(1024)
            
            if recv_data:
                print(f"Received: {recv_data!r} from connection")
                # Echo the exact same data back to the client immediately
                sock.sendall(recv_data)
            else:
                # No data means the client closed the connection
                print(f"Closing connection to {sock.getpeername()}")
                sel.unregister(sock)
                sock.close()
                
        except (ConnectionResetError, BrokenPipeError):
            # Gracefully handle abrupt client disconnects
            print("Client disconnected abruptly.")
            sel.unregister(sock)
            sock.close()

def start_server(host="127.0.0.1", port=65432):
    """Sets up the listening socket and enters the event loop."""
    # Create an IPv4 TCP socket
    server_sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    
    # Avoid "Address already in use" errors on restart
    server_sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    
    server_sock.bind((host, port))
    server_sock.listen()
    print(f"Listening on {(host, port)}")
    
    # Crucial step: Set the listening socket to non-blocking mode
    server_sock.setblocking(False)
    
    # Register the listening socket to look out for incoming connections (Read events)
    sel.register(server_sock, selectors.EVENT_READ, data=None)

    try:
        while True:
            # Block until a registered socket is ready for I/O operations
            events = sel.select(timeout=None)
            for key, mask in events:
                if key.data is None:
                    # If data is None, it came from our listening socket -> accept new connection
                    accept_wrapper(key.fileobj)
                else:
                    # If data exists, it's an active client socket -> read and echo data
                    service_connection(key, mask)
    except KeyboardInterrupt:
        print("\nServer shutting down gracefully.")
    finally:
        sel.close()

if __name__ == "__main__":
    start_server()