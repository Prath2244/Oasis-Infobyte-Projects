# Chat Application — Terminal-Based Socket Chat

A lightweight two-way chat app built with raw Python sockets. One script
runs as the server, the other as the client, and they exchange messages
over a local TCP connection in real time using background threads.

## Features

| Feature | Details |
|---|---|
| Two-way messaging | Both server and client can send and receive at any time |
| Threaded I/O | A background thread listens for incoming messages while the main thread waits for input, so neither side blocks the other |
| Clean terminal UX | Server clears and redraws the input prompt so incoming messages don't jumble the "You:" line |
| Enhanced client prompt | Client uses `prompt_toolkit` for a stable, colored input line (`Server:` messages shown in yellow) |

## Tech Stack

- **Networking:** `socket` (Python standard library, TCP/`AF_INET`)
- **Concurrency:** `threading` (standard library)
- **Client UI:** `prompt_toolkit`

## Setup

```bash
pip install prompt_toolkit
```

`server.py` has no extra dependencies beyond the Python standard library.

## Usage

Run each script in its own terminal window, server first:

```bash
# Terminal 1
python server.py

# Terminal 2
python client.py
```

Type a message and press Enter in either terminal — it appears instantly
in the other, prefixed with `Client:` or `Server:`.

## Known Limitations

- Hardcoded to `127.0.0.1:55555` — to chat across two machines, change
  `HOST` in both files to the server's real IP address and ensure the
  port is reachable (firewall/port forwarding).
- `server.listen(1)` accepts only **one** client connection at a time —
  this is a 1-to-1 chat, not a multi-user chatroom.
- No encryption — messages are sent as plain text over the socket, so
  this is intended for local/learning use, not production messaging.
