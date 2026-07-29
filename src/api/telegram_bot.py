import os
import json
import logging
import asyncio
from telegram import Update
from telegram.ext import ApplicationBuilder, CommandHandler, MessageHandler, filters, ContextTypes
from src.processor.document_processor import DocumentProcessor

# Setup logging
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)

# Initialize Processor
# Note: Ensure OCR_SERVER_URL and TELEGRAM_BOT_TOKEN are set in environment
processor = DocumentProcessor(server_url=os.getenv("OCR_SERVER_URL", "http://127.0.0.1:10000"))

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "👋 Welcome to the Smart Doc Scanner Bot!\n\n"
        "Send me a photo of an Aadhaar Card, PAN Card, or Travel Voucher, "
        "and I will extract and validate the details for you using AI."
    )

async def handle_document(update: Update, context: ContextTypes.DEFAULT_TYPE):
    # Determine if it's a photo or a document
    if update.message.photo:
        file = await update.message.photo[-1].get_file()
    elif update.message.document:
        if not update.message.document.mime_type.startswith('image/'):
            await update.message.reply_text("Please send an image file.")
            return
        file = await update.message.document.get_file()
    else:
        return

    status_message = await update.message.reply_text("🔄 Processing document... please wait.")
    
    # Download file
    file_path = f"temp_{file.file_id}.jpg"
    await file.download_to_drive(file_path)

    try:
        # Process document
        result = await asyncio.to_thread(processor.process_hierarchical, file_path)
        
        # Format response
        response_text = f"✅ *Scan Complete*\n\n"
        response_text += f"📄 *Type:* {result.get('document_type', 'Unknown')}\n"
        response_text += f"🎯 *Confidence:* {result.get('confidence_score', 0)*100:.1f}%\n\n"
        
        # Add extracted data (excluding internal fields)
        response_text += "📝 *Extracted Data:*\n"
        for key, value in result.items():
            if key not in ['document_type', 'confidence_score', 'validation', 'raw_text', 'error']:
                response_text += f"• *{key}:* {value}\n"
        
        # Add validation errors if any
        validation = result.get('validation', {})
        if not validation.get('is_valid', True):
            response_text += f"\n⚠️ *Validation Issues:*\n"
            for error in validation.get('errors', []):
                response_text += f"• {error}\n"

        await status_message.edit_text(response_text, parse_mode='Markdown')
        
    except Exception as e:
        logging.error(f"Error processing document: {e}")
        await status_message.edit_text(f"❌ Error: {str(e)}")
    finally:
        # Cleanup
        if os.path.exists(file_path):
            os.remove(file_path)

if __name__ == '__main__':
    token = os.getenv("TELEGRAM_BOT_TOKEN")
    if not token:
        print("Error: TELEGRAM_BOT_TOKEN environment variable not set.")
    else:
        application = ApplicationBuilder().token(token).build()
        
        start_handler = CommandHandler('start', start)
        msg_handler = MessageHandler(filters.PHOTO | filters.Document.IMAGE, handle_document)
        
        application.add_handler(start_handler)
        application.add_handler(msg_handler)
        
        print("Bot is running...")
        application.run_polling()
