
import os
import re
from datetime import datetime, timedelta, timezone

from telegram import Update, ChatPermissions
from telegram.ext import (
    Application,
    MessageHandler,
    ContextTypes,
    filters,
)

TOKEN = os.environ["BOT_TOKEN"]


async def is_admin(update, context):
    user = update.effective_user
    chat = update.effective_chat

    if not user or not chat:
        return False

    member = await context.bot.get_chat_member(chat.id, user.id)
    return member.status in ("administrator", "creator")


async def mute_all(update, context):
    await context.bot.set_chat_permissions(
        update.effective_chat.id,
        ChatPermissions(can_send_messages=False)
    )
    await update.message.reply_text("🔇 سکوت همگانی فعال شد.")


async def unmute_all(update, context):
    permissions = ChatPermissions(
        can_send_messages=True,
        can_send_audios=True,
        can_send_documents=True,
        can_send_photos=True,
        can_send_videos=True,
        can_send_video_notes=True,
        can_send_voice_notes=True,
        can_send_polls=True,
        can_send_other_messages=True,
        can_add_web_page_previews=True,
    )

    await context.bot.set_chat_permissions(
        update.effective_chat.id,
        permissions
    )
    await update.message.reply_text("🔊 سکوت همگانی برداشته شد.")


async def mute_user(update, context):
    msg = update.message
    target = msg.reply_to_message

    if not target or not target.from_user:
        await msg.reply_text("برای سکوت کردن، روی پیام شخص ریپلای کن.")
        return

    if target.from_user.id == context.bot.id:
        return

    if target.from_user.id == update.effective_user.id:
        await msg.reply_text("نمی‌تونی خودت رو سکوت کنی!")
        return

    seconds = 0
    match = re.search(r"سکوت\s+(\d+)", msg.text)

    if match:
        seconds = int(match.group(1)) * 60

    until = None
    if seconds:
        until = datetime.now(timezone.utc) + timedelta(seconds=seconds)

    await context.bot.restrict_chat_member(
        update.effective_chat.id,
        target.from_user.id,
        ChatPermissions(can_send_messages=False),
        until_date=until,
    )

    await msg.reply_text("🔇 کاربر سکوت شد.")


async def unmute_user(update, context):
    target = update.message.reply_to_message

    if not target or not target.from_user:
        await update.message.reply_text(
            "برای رفع سکوت، روی پیام شخص ریپلای کن."
        )
        return

    permissions = ChatPermissions(
        can_send_messages=True,
        can_send_audios=True,
        can_send_documents=True,
        can_send_photos=True,
        can_send_videos=True,
        can_send_video_notes=True,
        can_send_voice_notes=True,
        can_send_polls=True,
        can_send_other_messages=True,
        can_add_web_page_previews=True,
    )

    await context.bot.restrict_chat_member(
        update.effective_chat.id,
        target.from_user.id,
        permissions,
    )

    await update.message.reply_text("🔊 سکوت کاربر برداشته شد.")


async def handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    msg = update.message

    if not msg or not msg.text:
        return

    if not await is_admin(update, context):
        return

    text = msg.text.strip()

    if text == "سکوت همگانی":
        await mute_all(update, context)

    elif text == "رفع سکوت همگانی":
        await unmute_all(update, context)

    elif text.startswith("رفع سکوت"):
        await unmute_user(update, context)

    elif text.startswith("سکوت"):
        await mute_user(update, context)


def main():
    app = Application.builder().token(TOKEN).build()

    app.add_handler(
        MessageHandler(filters.TEXT & ~filters.COMMAND, handler)
    )

    print("ربات فعال شد!")
    app.run_polling()


if __name__ == "__main__":
    main()
