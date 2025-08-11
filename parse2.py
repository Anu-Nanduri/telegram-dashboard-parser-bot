import re
import io
import logging
import asyncio
import pandas as pd
import dataframe_image as dfi

from telegram import Update
from telegram.ext import ApplicationBuilder, CommandHandler, MessageHandler, filters, ContextTypes

logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)

BOT_TOKEN = "8443121141:AAGZA8GhYmD9mBO9RAm0OE2KnVUS8X6t2Z4"  # Replace with your actual Telegram bot token


def parse_new_format_message(text):
    # Extract date and time for caption (e.g., Date :10-AUG-25 TIME: 12:50)
    date_match = re.search(r'Date\s*:\s*([\d]{1,2}-[A-Z]{3}-[\d]{2,4})', text, re.I)
    time_match = re.search(r'TIME\s*:\s*([\d]{1,2}:[\d]{2})', text, re.I)
    date_str = date_match.group(1) if date_match else None
    time_str = time_match.group(1) if time_match else None
    caption = f"Date: {date_str} Time: {time_str}" if date_str and time_str else "Dashboard"

    line_pattern = re.compile(
        r'(\d+)\s*-\s*(\d+)/\((\d+):(\d+)\)/(\d+)/\((\d+):(\d+)\)', re.I)

    data = []
    headers = ["OB Agent", "AGENT Live FTD", "AGENT Live MTD", "Jio MNP FTD", "Jio MNP MTD"]

    for line in text.splitlines():
        match = line_pattern.match(line.strip())
        if match:
            ob_agent = match.group(1)
            agent_live_ftd = int(match.group(2))
            agent_live_mtd = int(match.group(3))
            jio_mnp_ftd = int(match.group(5))
            jio_mnp_mtd = int(match.group(7))
            data.append([ob_agent, agent_live_ftd, agent_live_mtd, jio_mnp_ftd, jio_mnp_mtd])

    if not data:
        return None, caption

    df = pd.DataFrame(data, columns=headers)
    return df, caption


def parse_second_format_message(text):
    # Extract date/time loosely (support formats like "10 AUG", "10-AUG-25", etc.)
    date_match = re.search(r'(\d{1,2}[- ]?[A-Z]{3}[- ]?\d{0,4})', text, re.I)
    time_match = re.search(r'(\d{1,2}:\d{2}(:\d{2})?)', text)
    date_str = date_match.group(1).replace(' ', '-') if date_match else None
    time_str = time_match.group(1) if time_match else None
    caption = f"Date: {date_str} Time: {time_str}" if date_str and time_str else "Dashboard"

    line_pattern = re.compile(
        r'^(.+?)\s*-\s*\((\d+),(\d+),(\d+)\)/\((\d+),(\d+),(\d+)\)/\((\d+),(\d+)\)$',
        re.I)

    data = []
    headers = [
        "Agency",
        "Jio FTD", "Jio MTD", "Jio TOTAL",
        "VI FTD", "VI MTD", "VI TOTAL",
        "Others FTD", "Others MTD"
    ]

    for line in text.splitlines():
        match = line_pattern.match(line.strip())
        if match:
            row = [match.group(1).strip()] + [int(n) for n in match.groups()[1:]]
            data.append(row)

    if not data:
        return None, caption

    df = pd.DataFrame(data, columns=headers)
    return df, caption


def parse_universal_flexible(text):
    # Extract date/time for caption
    date_match = re.search(r'(\d{1,2}[- ]?[A-Z]{3}[- ]?\d{2,4})', text, re.I)
    time_match = re.search(r'(\d{1,2}:\d{2}(:\d{2})?)', text)
    date_str = date_match.group(1).replace(' ', '-') if date_match else ''
    time_str = time_match.group(1) if time_match else ''
    caption = f"Date: {date_str} Time: {time_str}".strip()
    if caption == "Date:  Time:":
        caption = "Dashboard"

    lines = [line.strip() for line in text.splitlines() if line.strip()]

    header_keywords = ['agent', 'agency', 'ftd', 'mtd', 'total', 'jio', 'vi', 'others', 'date', 'time']
    header_line = None

    for line in lines:
        if any(kw in line.lower() for kw in header_keywords):
            header_line = line
            break

    if not header_line and lines:
        header_line = max(lines, key=lambda l: sum(l.count(d) for d in [' ', '/', ':', '(', ')', ',']))

    raw_headers = re.split(r'[ /:(),]+', header_line) if header_line else []
    headers = [h.strip() for h in raw_headers if h.strip()]

    data_lines = [line for line in lines if line != header_line and re.search(r'\d', line)]

    parsed_rows = []
    for line in data_lines:
        if '-' in line:
            parts = line.split('-', 1)
        elif ':' in line:
            parts = line.split(':', 1)
        else:
            parts = [line, '']

        label = parts[0].strip()
        data_part = parts[1].strip()

        numbers = re.findall(r'\d+', data_part)

        row = [label] + numbers
        parsed_rows.append(row)

    if not parsed_rows:
        return None, caption

    max_cols = max(len(row) for row in parsed_rows)
    for row in parsed_rows:
        while len(row) < max_cols:
            row.append('')

    if len(headers) < max_cols:
        headers.extend([f"Col{i}" for i in range(len(headers)+1, max_cols+1)])
    elif len(headers) > max_cols:
        headers = headers[:max_cols]

    if headers:
        first_header = headers[0].lower()
        if first_header not in ['label', 'agency', 'agent', 'name']:
            headers[0] = 'Label'
    else:
        headers = ['Label'] + [f"Col{i}" for i in range(1, max_cols)]

    df = pd.DataFrame(parsed_rows, columns=headers)
    return df, caption


def create_styled_image(df, caption):
    styled = df.style.set_caption(caption) \
        .set_table_styles([
            {'selector': 'caption',
             'props': [('color', 'black'),
                       ('font-size', '16px'),
                       ('text-align', 'center'),
                       ('font-weight', 'bold')]},
            {'selector': 'th',
             'props': [('background-color', '#D3D3D3'), ('font-weight', 'bold')]}
        ]) \
        .set_properties(**{'text-align': 'center'})

    img_bytes = io.BytesIO()
    dfi.export(styled, img_bytes, max_rows=-1)
    img_bytes.seek(0)
    return img_bytes


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "Send me a text message with your tabular dashboard data.\n"
        "I support multiple common formats and will generate a dashboard JPEG with date/time."
    )


async def process_text(update: Update, context: ContextTypes.DEFAULT_TYPE):
    logging.info("Received text message for dashboard generation.")
    text = update.message.text

    parsers = [parse_new_format_message, parse_second_format_message, parse_universal_flexible]

    df = None
    caption = None
    for parser in parsers:
        try:
            df, caption = parser(text)
            if df is not None:
                break
        except Exception as e:
            logging.warning(f"Parser {parser.__name__} failed: {e}")
            continue

    if df is None or df.empty:
        await update.message.reply_text(
            "Thanks for your message! Currently, I couldn't parse the dashboard data, "
            "but I'm always here to help. Please send your data in a supported format."
        )
        return

    try:
        # Run export in background thread due to Playwright sync calls within async handlers
        img_bytes = await asyncio.to_thread(create_styled_image, df, caption)

        await context.bot.send_photo(
            chat_id=update.effective_chat.id,
            photo=img_bytes,
            caption=caption
        )
    except Exception as e:
        logging.error(f"Error generating or sending dashboard image: {e}")
        await update.message.reply_text(
            "Sorry, an error occurred while creating or sending the dashboard image."
        )


def main():
    app = ApplicationBuilder().token(BOT_TOKEN).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, process_text))

    logging.info("Bot started and polling for messages...")
    app.run_polling()


if __name__ == "__main__":
    main()