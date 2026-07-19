# BMI Calculator — Desktop App with Trend Tracking

A Tkinter desktop app that calculates Body Mass Index, saves each result
to a local SQLite database under the user's name, and plots BMI history
over time with Matplotlib.

## Features

| Feature | Details |
|---|---|
| BMI calculation | Standard formula: `weight (kg) / height (m)²` |
| Category classification | Underweight / Normal / Overweight-Obese |
| Input validation | Rejects empty fields, non-numeric input, and out-of-range values (height 0.5–3.0 m, weight 2–500 kg) |
| Persistent history | Every calculation is saved to `data.db` (SQLite), keyed by name |
| Trend chart | "Show Trend" plots a user's BMI history over time with Matplotlib |

## Tech Stack

- **GUI:** Tkinter (Python standard library)
- **Storage:** SQLite (`sqlite3`, standard library) — stored in `data.db`
- **Charting:** Matplotlib

## Setup

```bash
pip install matplotlib
python bmi.py
```

`data.db` is created automatically in the project folder on first run.

## Usage

1. Enter a **name**, **weight (kg)**, and **height (m)**, then click
   **Calculate & Save**. The BMI and category appear below the form, and
   the entry is saved to the database.
2. Click **Show Trend** (with the same name entered) to plot that
   person's BMI history as a line chart.

## Known Limitations

- `data.db` is a plain SQLite file with no encryption — don't store real
  personal health data in it beyond local testing.
- History is looked up by name only (no separate user IDs), so two people
  with the same name would share a trend line.
- BMI is a simple screening metric and doesn't account for muscle mass,
  age, or body composition — this project is for learning purposes, not
  medical use.
