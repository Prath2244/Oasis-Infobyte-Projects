import socket
import threading
from prompt_toolkit import print_formatted_text, HTML
from prompt_toolkit.shortcuts import PromptSession

HOST = '127.0.0.1'
PORT = 55555

def receive_messages(client_socket):
    while True:
        try:
            message = client_socket.recv(1024).decode('utf-8')
            if not message: break
            
            # This prints ABOVE the current input line
            print_formatted_text(HTML(f"<b><ansiyellow>Server:</ansiyellow></b> {message}"))
        except:
            break

def start_client():
    client = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    client.connect((HOST, PORT))
    
    # Session keeps the input line stable
    session = PromptSession()
    
    print_formatted_text(HTML("<ansigreen>Connected to Server!</ansigreen>"))

    threading.Thread(target=receive_messages, args=(client,), daemon=True).start()

    while True:
        try:
            # This is like input(), but smarter
            msg = session.prompt("You: ")
            if msg:
                client.send(msg.encode('utf-8'))
        except KeyboardInterrupt:
            break

if __name__ == "__main__":
    start_client()