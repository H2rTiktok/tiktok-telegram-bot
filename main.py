import logging
import requests
from telegram import Update
from telegram.ext import (
    ApplicationBuilder,
    CommandHandler,
    ContextTypes,
    MessageHandler,
    filters,
)

# 1. إعداد نظام التتبع والتسجيل (Logging)
logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    level=logging.INFO,
)
logger = logging.getLogger(__name__)

# التوكن الخاص بك
TOKEN = "8923647953:AAEErThqj9ziZTPn_430Z-XELpHx0YSvBIk"


async def start_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
  """دالة للترحيب بالمستخدم عند إرسال /start"""
  user = update.effective_user
  welcome_text = (
      f"مرحباً بك يا <b>{user.first_name}</b> 👋\n\n"
      "أنا بوت احترافي لتحميل مقاطع تيك توك 🎬\n"
      "• بدون علامة مائية 🚫\n"
      "• بجودة عالية ⚡\n\n"
      "فقط قم بإرسال رابط الفيديو وسأقوم بتحميله لك فوراً.\n\n"
      "<b>Developer: H2r</b>"
  )
  await update.message.reply_text(welcome_text, parse_mode="HTML")


async def handle_tiktok(update: Update, context: ContextTypes.DEFAULT_TYPE):
  """دالة رئيسية لمعالجة روابط تيك توك وجلب الفيديوهات"""
  message = update.message
  url = message.text.strip()

  # التحقق من صحة وجود رابط تيك توك في الرسالة
  if "tiktok.com" in url or "vm.tiktok.com" in url:
    processing_msg = await message.reply_text(
        "⏳ <b>جاري معالجة الطلب...</b>\nيرجى الانتظار قليلاً.", parse_mode="HTML"
    )

    try:
      # استدعاء واجهة برمجة التطبيقات (API) الخاصة بتيك توك
      api_endpoint = f"https://tikwm.com/api/?url={url}"
      response = requests.get(api_endpoint, timeout=20)
      res_data = response.json()

      if res_data.get("code") == 0:
        video_data = res_data["data"]
        video_url = video_data["play"]  # رابط الفيديو الصافي
        title = video_data.get("title", "فيديو تيك توك")
        author = video_data.get("author", {}).get("nickname", "غير معروف")
        duration = video_data.get("duration", 0)

        # إضافة الحقوق H2r في الوصف أسفل الفيديو
        caption = (
            f"🎬 <b>العنوان:</b> {title}\n"
            f"👤 <b>الناشر:</b> {author}\n"
            f"⏱ <b>المدة:</b> {duration} ثوانٍ\n\n"
            "📥 <b>تم التحميل بنجاح.</b>\n"
            "───────────────\n"
            "🤖 <b>Bot By: H2r</b>"
        )

        # إرسال الفيديو للمستخدم
        await message.reply_video(
            video=video_url, caption=caption, parse_mode="HTML"
        )

        # حذف رسالة الانتظار لتنظيف المحادثة
        await processing_msg.delete()
      else:
        logger.warning(f"فشل جلب الفيديو من الرابط: {url}")
        await processing_msg.edit_text(
            "❌ <b>عذراً، تعذر جلب الفيديو.</b>\nتأكد من أن الرابط صحيح وحساب النشر عام (ليس خاصاً).",
            parse_mode="HTML",
        )

    except requests.exceptions.Timeout:
      logger.error("انتهت مهلة الاتصال بالخادم الخارجي (Timeout).")
      await processing_msg.edit_text(
          "⚠️ <b>خطأ في الاتصال:</b> استغرق الخادم وقتاً طويلاً، حاول مرة أخرى لاحقاً."
      )
    except Exception as e:
      logger.exception(f"خطأ غير متوقع: {e}")
      await processing_msg.edit_text(
          "⚠️ <b>عذراً، حدث خطأ تقني غير متوقع.</b> حاول مجدداً لاحقاً."
      )
  else:
    await message.reply_text(
        "⚠️ <b>رابط غير صالح!</b>\nالرجاء إرسال رابط تيك توك صحيح فقط.",
        parse_mode="HTML",
    )


def main():
  """دالة تشغيل وإدارة البوت"""
  app = ApplicationBuilder().token(TOKEN).build()

  # تسجيل المعالجات (Handlers)
  app.add_handler(CommandHandler("start", start_command))
  app.add_handler(
      MessageHandler(filters.TEXT & (~filters.COMMAND), handle_tiktok)
  )

  logger.info("🚀 تم تشغيل البوت الاحترافي بنجاح.. بانتظار استلام الروابط.")
  app.run_polling()


if __name__ == "__main__":
  main()
