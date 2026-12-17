"""RED TAXI private menu; no region selection."""
import os
from html import escape
from pathlib import Path
from telegram import InlineKeyboardButton, InlineKeyboardMarkup, ReplyKeyboardMarkup
from telegram.ext import CallbackQueryHandler, ConversationHandler, MessageHandler, filters
from bot.presentation import menu_button, send_brand_sticker
from bot.regions import TASHKENT, clear_application, get_region

MENU_DRIVER = "Ulanish uchun Ariza"
MENU_BRAND = "Brend Ariza"
MENU_SPECTRE = "Spectre Energyga ariza"
MENU_CONTACT = "Bog'lanish uchun"
MENU_OFFICE = "Ofis manzili"
MENU_REGION = "Hududni almashtirish"  # Compatibility with old clients only.

def main_keyboard(region=TASHKENT):
    return ReplyKeyboardMarkup([
        [menu_button("🚕 " + MENU_DRIVER, "success", icon="DRIVER")],
        [menu_button("🎨 " + MENU_BRAND, icon="BRAND"), menu_button("⚡ " + MENU_SPECTRE, icon="SPECTRE")],
        [menu_button("📞 " + MENU_CONTACT, icon="CONTACT"), menu_button("📍 " + MENU_OFFICE, icon="LOCATION")],
    ], resize_keyboard=True)

MAIN_KEYBOARD = main_keyboard()

async def show_menu(update, context):
    if not update.effective_chat or update.effective_chat.type != "private":
        return ConversationHandler.END
    get_region(context)
    await update.effective_message.reply_text(
        "🚕 <b>RED TAXI botiga xush kelibsiz!</b>\n\nBu yerda taksoparkimizga ulanish, avtomobilingizni brendlash yoki Spectre Energy bo‘yicha ariza yuborishingiz mumkin.\n\n📝 <b>Ulanish uchun ariza</b> — ma’lumot va hujjatlaringizni yuboring.\n🎨 <b>Brend ariza</b> — avtomobilni brendlash uchun murojaat qiling.\n⚡ <b>Spectre Energy</b> — tegishli arizani to‘ldiring.\n📞 <b>Bog‘lanish</b> — operatorimiz bilan aloqa qiling.\n📍 <b>Ofis manzili</b> — ofis ma’lumotlarini ko‘ring.\n\nKerakli bo‘limni tanlang:",
        parse_mode="HTML", reply_markup=main_keyboard())
    return ConversationHandler.END

async def start(update, context):
    if not update.effective_chat or update.effective_chat.type != "private":
        return ConversationHandler.END
    clear_application(context)
    if update.effective_user:
        context.bot_data.get("pending_user_replies", {}).pop(update.effective_user.id, None)
    await send_brand_sticker(update.effective_message, "WELCOME")
    return await show_menu(update, context)

async def require_region(update, context, allowed_regions=None):
    if not update.effective_chat or update.effective_chat.type != "private":
        return False
    get_region(context)
    return True

async def on_region_choice(update, context):
    await update.callback_query.answer()
    return await start(update, context)

def build_region_handler():
    return CallbackQueryHandler(on_region_choice, pattern=r"^region:")

async def show_contact(update, context):
    if not await require_region(update, context):
        return ConversationHandler.END
    clear_application(context)
    await update.effective_message.reply_text(
        "📞 <b>RED TAXI — bog‘lanish</b>\n\nTelefon: +998 55 515 00 17\nTelegram: @Wb_Red_taxi",
        parse_mode="HTML", reply_markup=main_keyboard())
    return ConversationHandler.END

def build_contact_handler():
    return MessageHandler(filters.ChatType.PRIVATE & filters.Regex(r"^(?:(?:📞|📱) )?Bog'lanish uchun$"), show_contact)

async def show_office(update, context):
    if not await require_region(update, context):
        return ConversationHandler.END
    clear_application(context)
    address = os.environ.get("OFFICE_ADDRESS", "").strip()
    landmark = os.environ.get("OFFICE_LANDMARK", "").strip()
    text = "📍 <b>RED TAXI — Toshkent ofisi</b>"
    text += "\n\nManzil: " + escape(address) if address else "\n\nOfis manzili tez orada qo‘shiladi."
    if landmark:
        text += "\nMo‘ljal: " + escape(landmark)
    url = os.environ.get("OFFICE_MAP_URL", "").strip()
    keyboard = InlineKeyboardMarkup([[InlineKeyboardButton("📍 Xaritada ochish", url=url)]]) if url else None
    photo = Path(__file__).resolve().parents[1] / "templates" / "office.jpg"
    if photo.is_file():
        with photo.open("rb") as stream:
            await update.effective_message.reply_photo(photo=stream, caption=text, parse_mode="HTML", reply_markup=keyboard)
    else:
        await update.effective_message.reply_text(text, parse_mode="HTML", reply_markup=keyboard)
    return ConversationHandler.END

def build_office_handler():
    return MessageHandler(filters.ChatType.PRIVATE & filters.Regex(r"^(?:📍 )?Ofis manzili$"), show_office)

async def cancel(update, context):
    clear_application(context)
    return await show_menu(update, context)
