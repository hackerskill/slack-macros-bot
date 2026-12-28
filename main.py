import os
import logging
import json
from pathlib import Path
from dotenv import load_dotenv
from slack_bolt import App
from slack_bolt.adapter.socket_mode import SocketModeHandler

load_dotenv()

app_token=os.environ.get("SLACK_APP_TOKEN")
user_token=os.environ.get("SLACK_USER_TOKEN")
signing_secret=os.environ.get("SLACK_SIGNING_SECRET")
authorised_user_id=os.environ.get("SLACK_AUTHORISED_USER_ID")
db_path=Path(os.environ.get("DB_PATH", "db.json"))

app=App(token=app_token, signing_secret=signing_secret)

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s"
)

commands = json.loads(db_path.read_text(encoding="utf-8"))

@app.event("message")
def message_handler(event, client, logger):
    if event.get("subtype") is not None:
        return

    user=event.get("user")
    channel=event.get("channel")
    ts=event.get("ts")
    text = (event.get("text") or "").strip()

    if user != authorised_user_id:
        return

    if text[:1] != "?":
        return

    if text[1:] not in commands:
        logger.info(f"Unknown command: {text}")
        return
    else:
        response = commands.get(text[1:], "Command not found")

    logger.info(f"Executing command for {text}, response: {response}")

    client.chat_postMessage(channel=channel, text=response, token=user_token)
    client.chat_delete(channel=channel, ts=ts, token=user_token)

if __name__ == "__main__":
    if app_token:
        SocketModeHandler(app, app_token).start()
    else:
        app.start(port=int(os.environ.get("PORT", 3000)))
