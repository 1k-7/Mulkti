FROM python:3.11-slim

# 1. Install System Tools (Crucial for /exec and /sh capabilities)
# We install gcc and python3-dev to compile C extensions (like uvloop/tgcrypto)
RUN apt-get update && apt-get install -y \
    gcc \
    python3-dev \
    git \
    curl \
    wget \
    iputils-ping \
    dnsutils \
    ffmpeg \
    zip \
    unzip \
    && rm -rf /var/lib/apt/lists/*

# 2. Set working directory
WORKDIR /app

# 3. Install Python Dependencies
# We install Pyrogram, Telethon, and their speedups (TgCrypto, Uvloop)
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# 4. Copy the bot code
COPY . .

# 5. Run the bot
CMD ["python", "bot.py"]
