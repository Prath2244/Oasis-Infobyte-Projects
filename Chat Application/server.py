import socket
import threading
import sys

# Configuration
HOST = '127.0.0.1'
PORT = 55555

def receive_messages(client_socket):
    while True:
        try:
            message = client_socket.recv(1024).decode('utf-8')
            if not message: break
            
            # Clear the current "You: " line, print message, then restore "You: "
            sys.stdout.write('\r' + ' ' * 50 + '\r') # Clear line
            print(f"Client: {message}")
            sys.stdout.write("You: ")
            sys.stdout.flush()
        except:
            break

def start_server():
    server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    server.bind((HOST, PORT))
    server.listen(1)
    print(f"Server waiting for connection...")

    conn, addr = server.accept()
    print(f"Connected to Client!")

    threading.Thread(target=receive_messages, args=(conn,), daemon=True).start()

    while True:
        # We only print "You: " once and stay on that line
        msg = input("You: ")
        conn.send(msg.encode('utf-8'))
        # This keeps the terminal clean after you hit enter

if __name__ == "__main__":
    start_server()