from telebot.types import InlineKeyboardMarkup, InlineKeyboardButton
from bot_instance import bot

group_chat_id = -4634368956  # Replace with your actual group chat ID

# Store mapping from group message_id to user chat_id
reply_targets = {}

# Store mapping from admin chat_id to user chat_id for reply flow
admin_reply_state = {}

def send_payment_verification_to_group(user, price, ca, tx_hash, user_chat_id=None):
    text = (
        f"this user @{user}\n\n"
        f"selected this {price}\n"
        f"with this ca {ca}\n"
        f"and you are awaiting payment to start working\n"
        f"so please verify this {tx_hash} immediately"
    )
    markup = InlineKeyboardMarkup()
    reply_btn = InlineKeyboardButton("reply", callback_data=f"group_reply_{user_chat_id}")
    close_btn = InlineKeyboardButton("close", callback_data=f"group_close_{user_chat_id}")
    markup.add(reply_btn, close_btn)
    sent = bot.send_message(group_chat_id, text, reply_markup=markup)
    if user_chat_id:
        reply_targets[sent.message_id] = user_chat_id


def handle_group_callback(call):
    if call.data.startswith("group_reply_"):
        # Extract user_chat_id from callback data
        user_chat_id = call.data.split("group_reply_")[1]
        admin_reply_state[call.from_user.id] = user_chat_id
        bot.send_message(call.message.chat.id, "📝 Please send your reply now:\n\n✅ Text messages (with emojis)\n✅ Images (photos)\n✅ Stickers\n✅ Videos\n✅ GIFs/Animations\n✅ Documents\n✅ Voice messages\n\nJust send any of these directly to this chat!")
    elif call.data.startswith("group_close_"):
        bot.delete_message(call.message.chat.id, call.message.message_id)

# Handler to process admin replies in the group
@bot.message_handler(func=lambda message: message.chat.id == group_chat_id)
def handle_admin_reply(message):
    admin_id = message.from_user.id
    if admin_id in admin_reply_state:
        user_chat_id = admin_reply_state.pop(admin_id)
        
        try:
            # Handle different types of messages
            if message.text:
                # Text message (including emojis)
                bot.send_message(user_chat_id, f"{message.text}")
                print(f"Admin {admin_id} sent text to user {user_chat_id}: {message.text}")
                
            elif message.photo:
                # Image message - use highest resolution
                photo = message.photo[-1]  # Get highest resolution
                bot.send_photo(user_chat_id, photo.file_id, caption=message.caption)
                print(f"Admin {admin_id} sent photo to user {user_chat_id}")
                
            elif message.sticker:
                # Sticker message
                bot.send_sticker(user_chat_id, message.sticker.file_id)
                print(f"Admin {admin_id} sent sticker to user {user_chat_id}")
                
            elif message.animation:
                # GIF/Animation message
                bot.send_animation(user_chat_id, message.animation.file_id, caption=message.caption)
                print(f"Admin {admin_id} sent animation to user {user_chat_id}")
                
            elif message.video:
                # Video message
                bot.send_video(user_chat_id, message.video.file_id, caption=message.caption)
                print(f"Admin {admin_id} sent video to user {user_chat_id}")
                
            elif message.document:
                # Document message
                bot.send_document(user_chat_id, message.document.file_id, caption=message.caption)
                print(f"Admin {admin_id} sent document to user {user_chat_id}")
                
            elif message.voice:
                # Voice message
                bot.send_voice(user_chat_id, message.voice.file_id)
                print(f"Admin {admin_id} sent voice to user {user_chat_id}")
                
            elif message.video_note:
                # Video note (round video)
                bot.send_video_note(user_chat_id, message.video_note.file_id)
                print(f"Admin {admin_id} sent video note to user {user_chat_id}")
                
            else:
                # Fallback for other message types
                bot.send_message(user_chat_id, "Admin sent a message (unsupported format)")
                print(f"Admin {admin_id} sent unsupported message type to user {user_chat_id}")
            
            # Confirm to admin
            bot.send_message(message.chat.id, "✅ Reply sent to user successfully!")
            
        except Exception as e:
            print(f"Error sending admin reply: {e}")
            bot.send_message(message.chat.id, f"❌ Error sending reply: {str(e)}")
            # Put the admin back in reply state so they can try again
            admin_reply_state[admin_id] = user_chat_id
