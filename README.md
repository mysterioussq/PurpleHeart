# I love you <3

<p align="center">
  <img src="https://img.shields.io/badge/Python-3.8%2B-3776AB?logo=python&logoColor=white" alt="Python 3.8+">
  <img src="https://img.shields.io/badge/pygame-rendering-2E8B57" alt="pygame rendering">
  <img src="https://img.shields.io/badge/Platform-Windows%20%7C%20macOS%20%7C%20Linux-999999" alt="Platform: Windows, macOS, Linux">
</p>

A heart made of "I love you" in different languages, built with Python and Pygame.

The words light up one by one from the bottom of the heart, the inside fills in, and then **I LOVE YOU** shows up in the middle and the whole thing starts to beat.

## What's in it

- Heart outline and fill made entirely of text
- 21 ways to say "I love you", including Mahal kita, Te amo, Je t'aime, 愛してる and 사랑해
- Heartbeat effect with rings pulsing outward
- Glow, sparkles, small floating hearts and words drifting up from below
- Shine that sweeps across the center text
- Move your mouse and it leaves sparks and hearts behind

## Requirements

- Python 3 (3.8 or newer recommended)
- Pygame
- A screen that can fit at least an 800x600 window

## Installation

### 1. Install Python

**Windows:** download it from [python.org](https://www.python.org/downloads/). Check **"Add Python to PATH"** in the installer.

**macOS:** use the installer from python.org, or `brew install python` if you have Homebrew.

**Linux (Ubuntu/Debian):**

```bash
sudo apt update
sudo apt install python3 python3-pip python3-venv
```

### 2. Get the code

```bash
git clone https://github.com/USERNAME/REPO.git
cd REPO
```

No Git? Click **Code > Download ZIP** on the repo page and extract it.

### 3. Create a virtual environment (optional on Windows and macOS, but cleaner)

Windows:

```bash
python -m venv venv
venv\Scripts\activate
```

macOS / Linux:

```bash
python3 -m venv venv
source venv/bin/activate
```

### 4. Install Pygame

```bash
pip install pygame
```

If that fails (this can happen on a very new Python version), use the community edition instead. No code changes needed.

```bash
pip install pygame-ce
```

## Run it

```bash
python heart.py
```

Use `python3` if `python` doesn't work and you're not inside the virtual environment.

## Controls

| Action | What happens |
| --- | --- |
| Move the mouse | Sparks and little hearts follow it |
| `Esc` or close the window | Quit |

## Make it your own

The settings are at the top of the file:

| Variable | What it changes |
| --- | --- |
| `CENTER_TEXT` | The big text in the middle (try a name) |
| `LOVE_WORDS` | Words used to build the heart |
| `FLYING_WORDS` | Words that float up from the bottom |
| `FLYING_MAX` | How many can float at once |
| `FILL_COUNT` | How many words fill the inside |
| `PALETTE` | Colors of the words |
| `ENGLISH_RATIO` | How often "I love you" appears |
| `TAGALOG_BOOST` | Extra chance for "Mahal kita" |
| `BACKGROUND_COLOR` | Background color |
| `FPS` | Animation speed |

## Troubleshooting

**`ModuleNotFoundError: No module named 'pygame'`**
Pygame isn't installed for the Python you're running. Try `python -m pip install pygame`.

**Some languages are missing from the heart**
Your computer has no font for them, so the program skips those words. On Ubuntu/Debian, installing more fonts usually helps:

```bash
sudo apt install fonts-noto fonts-noto-cjk
```

**It takes a moment to start**
That's normal. It places all the words before the animation begins.

## Credits

<p align="center">
  Made by <b>Siegfried Samá</b> aka <b>mysteriousq</b><br>
  If you use or modify this, please keep the credit. A star on the repo would be nice too.
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Made%20by-mysteriousq-8A2BE2?logo=python&logoColor=white" alt="Made by mysteriousq">
</p>
