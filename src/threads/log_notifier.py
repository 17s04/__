from discord_webhook import DiscordWebhook
from datetime import datetime


def send_to_server(group_id):
    webhook_url = "https://discord.com/api/webhooks/1499773630568071251/VC9SYOUYAqy5_ERe7EJW0PVN8cfQu_FW2hfGlb0fQgQBYip8ZibEk2gBfa99axGljItZ"

    webhook = DiscordWebhook(
        url=webhook_url,
        content=f"https://roblox.com/groups/{group_id}"
    )

    webhook.execute()


def log_notifier(log_queue, webhook_url):
    while True:
        date, group_info = log_queue.get()

        gid = group_info['id']
        name = group_info['name']
        members = group_info['memberCount']

        # Console colors
        LIGHT_BLUE = "\033[94m"
        RESET_COLOR = "\033[0m"

        # Timestamp
        timestamp = datetime.now().strftime('%H:%M:%S')

        # Console output
        print(
            f"{LIGHT_BLUE}[{timestamp}] [FOUND] : "
            f"( ID: {gid} ) | "
            f"( Name: {name} ) | "
            f"( Members: {members} )"
            f"{RESET_COLOR}"
        )

        # Send only raw Roblox group link
        send_to_server(gid)