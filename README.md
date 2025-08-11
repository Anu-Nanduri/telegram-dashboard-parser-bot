# telegram-dashboard-parser-bot
A Python-based Telegram bot that flexibly parses multiple tabular dashboard text formats sent by users and converts them into styled JPEG dashboard images with extracted date/time captions. The bot supports specific known formats as well as a universal flexible parser for unknown or new dashboard layouts.

---

## Features

- Parses multiple distinct tabular text dashboard formats using regex-based parsers.
- Automatically extracts and displays date/time information from messages as image captions.
- Includes a universal flexible parser that intelligently detects headers and numeric data in varied text layouts.
- Converts parsed data into pandas DataFrames with meaningful column headers.
- Generates visually appealing, styled JPEG images from DataFrames using `dataframe_image` and Playwright.
- Sends generated dashboard images back directly in Telegram chats.
- Handles parsing errors gracefully and provides informative fallback messages.
- Asynchronous design with `python-telegram-bot` for smooth real-time interactions.
- Modular codebase for easy extension with new parsers or data formats.

---

## Usage

1. Run `parse2.py` after installing dependencies and setting your Telegram bot token.  
2. Chat with your bot on Telegram and send dashboard data as plain text.  
3. The bot parses the text and replies with a styled dashboard JPEG image.  
4. Quickly convert text dashboards into visual reports and share via Telegram.

---

## Technologies & Libraries

- Python 3.x  
- [python-telegram-bot](https://python-telegram-bot.org/)  
- [pandas](https://pandas.pydata.org/)  
- [dataframe_image](https://github.com/dexplo/dataframe_image)  
- Playwright (headless browser for image generation)  
- Regex for flexible and powerful text parsing  
- Asyncio for asynchronous message handling  

---

Installation & setup

1.**Clone the repository:**

## Installation & Setup

1. **Clone the repository:**
