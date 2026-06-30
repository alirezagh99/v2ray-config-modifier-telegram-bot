import os
import io
import telebot
from telebot import types
from dotenv import load_dotenv
from config_parser import (
    validate_config, is_valid_ipv4, parse_input_lines, 
    generate_configs_cross_product
)

# Load environment variables
load_dotenv()

BOT_TOKEN = os.getenv('BOT_TOKEN')
ADMIN_ID = int(os.getenv('ADMIN_ID', '0'))

# Initialize bot
bot = telebot.TeleBot(BOT_TOKEN)

# Store user sessions
user_sessions = {}


def create_admin_keyboard():
    """Create inline keyboard for admin panel."""
    markup = types.InlineKeyboardMarkup()
    markup.add(types.InlineKeyboardButton("Admin Panel", callback_data="admin_panel"))
    return markup


def get_user_info():
    """Get user count and IDs from sessions."""
    users = list(user_sessions.keys())
    return len(users), users


@bot.message_handler(commands=['start'])
def start_command(message):
    """Handle /start command."""
    user_id = message.from_user.id
    user_sessions[user_id] = {'state': 'idle'}
    
    welcome_text = (
        "Welcome to V2Ray Config Modifier Bot!\n\n"
        "Send me your V2Ray configs (VLESS, VMESS, WireGuard, or Trojan), "
        "one config per line, and I'll help you modify them.\n\n"
        "Supported formats:\n"
        "- vmess://...\n"
        "- vless://...\n"
        "- wireguard://...\n"
        "- trojan://...\n\n"
        "Just send your configs to get started!"
    )
    
    if user_id == ADMIN_ID:
        bot.send_message(message.chat.id, welcome_text, reply_markup=create_admin_keyboard())
    else:
        bot.send_message(message.chat.id, welcome_text)


@bot.callback_query_handler(func=lambda call: call.data == "admin_panel")
def admin_panel_callback(call):
    """Handle admin panel button press."""
    if call.from_user.id != ADMIN_ID:
        bot.answer_callback_query(call.id, "Access denied")
        return
    
    user_count, user_ids = get_user_info()
    
    admin_text = (
        f"Admin Panel\n\n"
        f"Total Users: {user_count}\n\n"
        f"User IDs:\n" + "\n".join([str(uid) for uid in user_ids])
    )
    
    bot.send_message(call.message.chat.id, admin_text)
    bot.answer_callback_query(call.id)


@bot.message_handler(func=lambda message: True)
def handle_message(message):
    """Handle all text messages."""
    user_id = message.from_user.id
    text = message.text.strip()
    
    # Initialize session if not exists
    if user_id not in user_sessions:
        user_sessions[user_id] = {'state': 'idle'}
    
    session = user_sessions[user_id]
    
    if session['state'] == 'idle':
        # First message: expect configs
        lines = parse_input_lines(text)
        
        # Validate all configs
        invalid_configs = [line for line in lines if not validate_config(line)]
        
        if invalid_configs:
            error_text = (
                "Invalid config format detected!\n\n"
                "Please ensure all configs start with one of:\n"
                "- vmess://\n"
                "- vless://\n"
                "- wireguard://\n"
                "- trojan://\n\n"
                "Invalid configs:\n" + "\n".join(invalid_configs[:5]) +
                ("\n..." if len(invalid_configs) > 5 else "")
            )
            bot.send_message(message.chat.id, error_text)
            return
        
        if not lines:
            bot.send_message(message.chat.id, "No configs provided. Please send your configs.")
            return
        
        # Store configs and ask for IPs
        session['configs'] = lines
        session['state'] = 'waiting_for_ips'
        
        bot.send_message(
            message.chat.id, 
            f"Received {len(lines)} config(s).\n\n"
            "Now send me the IP addresses (one per line, IPv4 only, no ports).\n"
            "Example:\n192.168.1.1\n10.0.0.1"
        )
    
    elif session['state'] == 'waiting_for_ips':
        # Second message: expect IPs
        lines = parse_input_lines(text)
        
        # Validate all IPs
        invalid_ips = [line for line in lines if not is_valid_ipv4(line)]
        
        if invalid_ips:
            error_text = (
                "Invalid IP format detected!\n\n"
                "Please ensure all IPs are valid IPv4 addresses without ports.\n"
                "Example: 192.168.1.1\n\n"
                "Invalid IPs:\n" + "\n".join(invalid_ips[:5]) +
                ("\n..." if len(invalid_ips) > 5 else "")
            )
            bot.send_message(message.chat.id, error_text)
            return
        
        if not lines:
            bot.send_message(message.chat.id, "No IPs provided. Please send the IP addresses.")
            return
        
        # Generate cross-product
        configs = session['configs']
        result_configs = generate_configs_cross_product(configs, lines)
        
        # Create text file with configs
        output_text = "\n".join(result_configs)
        file_content = f"Generated {len(result_configs)} config(s):\n\n{output_text}"
        
        # Create in-memory file
        file = io.BytesIO(file_content.encode('utf-8'))
        file.name = "modified_configs.txt"
        
        # Send file to user
        bot.send_message(message.chat.id, f"Generated {len(result_configs)} config(s). Here is your file:")
        bot.send_document(message.chat.id, file)
        
        # Reset session
        session['state'] = 'idle'
        session.pop('configs', None)


def main():
    """Start the bot."""
    print("Bot is starting...")
    bot.infinity_polling()


if __name__ == "__main__":
    main()
