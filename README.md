# Oasis-Infobyte-Projects
A collection of Python desktop and utility apps built during my internship
at Oasis Infobyte, covering GUI development, networking, APIs, and data
persistence.

---

### 🌤️ Weather App
A minimalist desktop weather app that shows real-time conditions for any
city — or your current location — with a single search or click. Type a
city name and instantly see temperature, humidity, wind speed, and
precipitation, all color-coded by how it actually feels outside (from
freezing blue to scorching red). No sign-up or API key required — it
pulls live data straight from Open-Meteo's free weather service, with a
one-click °C/°F toggle so the numbers make sense wherever you are.

**Tech:** Python · Tkinter · Open-Meteo API · Geolocation

---

### 📊 BMI Calculator
A personal health-tracking app that goes beyond a one-off calculation.
Enter your name, weight, and height to get an instant BMI reading and
category, and every result is automatically saved so you can watch your
trend over time. Hit "Show Trend" and a chart pops up plotting your BMI
history — a small project that turned a basic formula into something you
could actually use week over week.

**Tech:** Python · Tkinter · SQLite · Matplotlib

---

### 💬 Chat Application
A real-time, two-way chat built from scratch using raw network sockets —
no external chat service involved. One script runs as the server, another
as the client, and messages fly between them instantly over a live TCP
connection, powered by background threads so typing and receiving never
block each other. A hands-on deep dive into how messaging apps actually
move data under the hood.

**Tech:** Python · Sockets · Multithreading

---

### 🔐 Password Generator
A password generator that doesn't just spit out random characters — it
tells you how strong what it made actually is. Choose your length, toggle
uppercase letters, numbers, and symbols on or off, and even exclude
characters you don't want (goodbye, confusing `0` vs `O`), then copy the
result to your clipboard in a single click. Real-time strength feedback
nudges you toward passwords that are actually hard to crack.

**Tech:** Python · Tkinter

---

### 🎙️ Voice Assistant
A full-featured desktop voice assistant that understands both spoken and
typed commands. Ask it the time, search the web, check the weather, send
an email, set a reminder, or control a simulated smart home — all through
natural language, no rigid command syntax required. Built with a plugin
system, so adding a brand-new custom command is as simple as dropping in
one file. Every sensitive action (sending an email, flipping a smart-home
switch) always asks for confirmation first, so a misheard word can never
trigger something real by accident.

**Tech:** Python · Tkinter · Speech Recognition · Text-to-Speech · SMTP · Plugin Architecture

`⚠️ Note`
> 📄 Each project is self-contained with its own setup and usage instructions — refer to the `README.md` file within the respective project folder to run it.

