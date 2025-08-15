import json
import os
from datetime import date
import requests


DAY_COUNT = 14
SUPPORTED_STATIONS = [
    {"id": 76, "name": "Tammisaari"},
]
STRAPI_URL = "https://strapi-prod.ajovarma.hion.dev/api/timeslots"

UNIVERSAL_TOKEN = os.environ.get('UNIVERSAL_TOKEN')
TELEGRAM_BOT_TOKEN = os.environ.get('TELEGRAM_BOT_TOKEN')
TELEGRAM_CHAT_ID = os.environ.get('TELEGRAM_CHAT_ID')

assert UNIVERSAL_TOKEN, "UNIVERSAL_TOKEN environment variable is not set."
assert TELEGRAM_BOT_TOKEN, "TELEGRAM_BOT_TOKEN environment variable is not set."
assert TELEGRAM_CHAT_ID, "TELEGRAM_CHAT_ID environment variable is not set."


def fetch_timeslots(station_id):
    """Fetches available timeslots for a specific station from the Ajovarma API."""
    today = date.today().strftime("%Y-%m-%d")
    headers = {
        "accept": "application/json, text/plain, */*",
        "accept-language": "en-GB,en;q=0.7",
        "content-type": "application/json",
        "priority": "u=1, i",
        "sec-ch-ua": "\"Not)A;Brand\";v=\"8\", \"Chromium\";v=\"138\", \"Brave\";v=\"138\"",
        "sec-ch-ua-mobile": "?0",
        "sec-ch-ua-platform": "\"macOS\"",
        "sec-fetch-dest": "empty",
        "sec-fetch-mode": "cors",
        "sec-fetch-site": "cross-site",
        "sec-gpc": "1",
        "x-universal-token": UNIVERSAL_TOKEN,
        "Referer": "https://varaus.ajovarma.fi/"
    }
    body = {
        "stationId": station_id,
        "dayFrom": today,
        "dayCount": DAY_COUNT,
        "productId": 150,
        "lang": "fi",
        "serviceGroupId": 3,
        "source": "ONLINE"
    }
    
    response = requests.post(STRAPI_URL, headers=headers, data=json.dumps(body))
    response.raise_for_status()
    return response.json()

def process_timeslots(timeslots):
    """Processes the timeslots data to extract available slots."""
    available_slots = []
    if 'timeslots' in timeslots:
        for day_data in timeslots['timeslots']:
            day = day_data.get('day')
            slots = day_data.get('timeslots', [])
            if slots:
                for slot in slots:
                    start_time = slot.get('startTime', '').split('.')[0]
                    available_slots.append(f"{day} at {start_time}")
    return available_slots

def send_telegram_message(message):
    """Sends a message to a Telegram chat."""
    telegram_url = f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}/sendMessage"
    telegram_data = {
        "chat_id": TELEGRAM_CHAT_ID,
        "text": message,
    }
    response = requests.post(telegram_url, json=telegram_data)
    response.raise_for_status()

def escape_markdown(text):
    """Escapes special characters for Telegram's MarkdownV2."""
    escape_chars = r'_*[]()~`>#+-=|{}.!'
    return ''.join(f'\\{char}' if char in escape_chars else char for char in text)

def handler(event, context):
    """
    Fetches available Ajovarma timeslots for supported stations and sends them to a Telegram chat.
    """
    station_slots = {}

    try:
        for station in SUPPORTED_STATIONS:
            station_id = station["id"]
            station_name = station["name"]
            
            timeslots_data = fetch_timeslots(station_id)
            available_slots = process_timeslots(timeslots_data)

            if available_slots:
                station_slots[station_name] = available_slots

        if station_slots:
            message_parts = []
            for station_name, slots in station_slots.items():
                message_parts.append(f"*{station_name}*")
                message_parts.extend(slots)
                message_parts.append("")
            
            message = "Available Ajovarma times:\n\n" + "\n".join(message_parts)

            assert(len(message) < 4096), "Message exceeds Telegram's character limit."

            send_telegram_message(message)
        else:
            send_telegram_message("No available Ajovarma times found.")

        return {
            'statusCode': 200,
            'body': json.dumps({'message': 'success'} )
        }
        
    except requests.exceptions.RequestException as e:
        error_message = f"An error occurred: {escape_markdown(str(e))}"
        print(error_message)
        try:
            send_telegram_message(f"*Ajovarma Bot Error*\n\n{error_message}")
        except requests.exceptions.RequestException as telegram_e:
            print(f"Failed to send error to Telegram: {telegram_e}")
        
        return {
            'statusCode': 500,
            'body': json.dumps({'error': str(e)})
        }
