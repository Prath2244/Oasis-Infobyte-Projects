# Password Generator — Desktop App

A Tkinter desktop app that generates random passwords with configurable
length and character sets, gives live feedback on password strength, and
copies the result to your clipboard in one click.

## Features

| Feature | Details |
|---|---|
| Configurable length | Set any number of characters |
| Character set toggles | Include/exclude uppercase letters, numbers, and symbols (lowercase always included) |
| Character exclusion | Exclude specific characters (e.g. ambiguous `0`/`O`, `1`/`l`) |
| Strength note | Color-coded feedback: too short (red), missing variety (orange), all conditions met (green) |
| One-click copy | "Copy Password" saves the result to your system clipboard |

## Tech Stack

- **GUI:** Tkinter (Python standard library)
- **Randomness:** `random`, `string` (Python standard library)

## Setup

```bash
python pass.py
```

No third-party dependencies — everything used is part of the Python
standard library.

## Usage

1. Enter the desired number of characters (default: 10).
2. Toggle **Big Letters**, **Numbers**, and **Symbols** as needed.
3. Optionally type characters to exclude in the **Exclude these** field.
4. Click **OK** to generate, then **Copy Password** to copy it to your
   clipboard.

## Known Limitations

- Uses Python's `random` module, which is **not cryptographically
  secure** — fine for demos and low-stakes use, but for real security
  applications `secrets.choice()` should be used instead.
- The strength note is a simple heuristic (length + variety count), not
  a full entropy calculation.
- Excluding all characters from every enabled set empties the character
  pool entirely, which the app catches and warns about rather than
  generating an empty password.
