# V2Ray Config Modifier Telegram Bot

A Telegram Bot that receives V2Ray configs and IP addresses, validates them, and creates a cross-product of configs × IPs with the IP replaced in each config.

## Features

- Supports VLESS, VMESS, WireGuard, and Trojan configs
- Validates config format and IPv4 addresses
- Creates cross-product of configs × IPs
- Admin panel to view user statistics
- Simple and intuitive interface

## Setup

### 1. Get Bot Token

1. Open Telegram and message [@BotFather](https://t.me/botfather)
2. Send `/newbot` and follow the instructions
3. Copy the bot token

### 2. Get Your Telegram User ID

1. Message [@userinfobot](https://t.me/userinfobot) on Telegram
2. Copy your user ID

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure Environment

1. Copy `.env.example` to `.env`
2. Edit `.env` and add your bot token and user ID:

```
BOT_TOKEN=123456:ABC-DEF1234ghIkl-zyx57W2v1u123ew11
ADMIN_ID=123456789
```

### 5. Run the Bot

```bash
python bot.py
```

## Usage

### For Regular Users

1. Send `/start` to the bot
2. Send your V2Ray configs (one per line)
3. Send the IP addresses (one per line, IPv4 only, no ports)
4. Receive the modified configs

### Example

**Input Configs:**
```
vless://uuid1@1.1.1.1:443?security=tls#Server1
vless://uuid2@2.2.2.2:443?security=tls#Server2
```

**Input IPs:**
```
10.0.0.1
10.0.0.2
```

**Output:**
```
vless://uuid1@10.0.0.1:443?security=tls#Server1
vless://uuid1@10.0.0.2:443?security=tls#Server1
vless://uuid2@10.0.0.1:443?security=tls#Server2
vless://uuid2@10.0.0.2:443?security=tls#Server2
```

### For Admin

- Click the "Admin Panel" button to view:
  - Total number of users
  - List of user IDs

## Supported Config Formats

- `vmess://base64encodedjson`
- `vless://uuid@ip:port?params#name`
- `wireguard://privatekey@ip:port?params#name`
- `trojan://password@ip:port?params#name`

## Notes

- Only IPv4 addresses are supported (no IPv6)
- IPs should be sent without ports (e.g., `192.168.1.1`, not `192.168.1.1:443`)
- The original port in configs is preserved
- Output count = number of configs × number of IPs
