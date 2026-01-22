import asyncio
import io
import sys
import traceback
import os
import logging
from pyrogram import Client, filters
from pyrogram.types import Message
from telethon import TelegramClient

# --- CONFIGURATION ---
API_ID = int(os.getenv("API_ID"))
API_HASH = os.getenv("API_HASH")
BOT_TOKEN = os.getenv("BOT_TOKEN")
OWNER_ID = int(os.getenv("OWNER_ID"))

# Initialize Pyrogram (Main Controller)
app = Client(
    "pyrogram_session",
    api_id=API_ID,
    api_hash=API_HASH,
    bot_token=BOT_TOKEN
)

# Initialize Telethon (For use inside /eval)
# We use a file-based session so it persists in the container volume
tele_client = TelegramClient('telethon_session', API_ID, API_HASH)

# The Context Dictionary for /eval
# You can access these as @clients['pyro'] or @clients['tele']
clients = {
    "bsxcs": app,      # Your specific requested key
    "pyro": app,       # Short alias
    "tele": tele_client # Telethon instance
}

@app.on_message(filters.command("exec") & filters.user(OWNER_ID))
async def shell_runner(client, message):
    """Executes shell commands (bash)"""
    cmd = message.text.split(" ", 1)
    if len(cmd) < 2: return await message.reply("Give me a command.")
    
    msg = await message.reply("`Running...`")
    try:
        proc = await asyncio.create_subprocess_shell(
            cmd[1],
            stdout=asyncio.subprocess.PIPE,
            stderr=asyncio.subprocess.PIPE
        )
        stdout, stderr = await proc.communicate()
        output = (stdout.decode() + stderr.decode()).strip() or "No output."
        
        if len(output) > 4000:
            with open("out.txt", "w") as f: f.write(output)
            await message.reply_document("out.txt")
            os.remove("out.txt")
        else:
            await msg.edit(f"```bash\n{output}\n```")
    except Exception as e:
        await msg.edit(f"Error: {e}")

@app.on_message(filters.command("eval") & filters.user(OWNER_ID))
async def python_runner(client, message):
    """Executes Python code"""
    if len(message.command) < 2: return await message.reply("Give me code.")
    cmd = message.text.split(None, 1)[1]
    msg = await message.reply("`Running...`")
    
    # Redirect stdout
    old_stdout = sys.stdout
    sys.stdout = io.StringIO()
    
    try:
        # Wrap code in async function
        indented = "".join("    " + line for line in cmd.splitlines(True))
        exec_locals = {
            "client": client, 
            "message": message, 
            "clients": clients,
            "tele": tele_client,
            "os": os, 
            "sys": sys
        }
        exec(f"async def __ex():\n{indented}", globals(), exec_locals)
        await exec_locals["__ex"]()
        
        output = sys.stdout.getvalue()
        if not output: output = "Success."
    except Exception:
        output = traceback.format_exc()
    finally:
        sys.stdout = old_stdout
        
    if len(output) > 4000:
        with open("eval.txt", "w") as f: f.write(output)
        await message.reply_document("eval.txt")
        os.remove("eval.txt")
    else:
        await msg.edit(f"```python\n{output}\n```")

async def main():
    print("Starting Telethon...")
    await tele_client.start(bot_token=BOT_TOKEN)
    print("Starting Pyrogram...")
    await app.start()
    print("Bot is ready. Send /eval or /exec")
    await idle()
    await app.stop()
    await tele_client.disconnect()

if __name__ == "__main__":
    from pyrogram import idle
    app.run(main())
