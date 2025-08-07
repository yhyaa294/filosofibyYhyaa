import logging
import os
from datetime import datetime
from dotenv import load_dotenv
from telegram import Update
from telegram.ext import Application, ApplicationBuilder, CommandHandler, ContextTypes
from apscheduler.schedulers.asyncio import AsyncIOScheduler
import database

# Load environment variables from .env file
load_dotenv()
TELEGRAM_TOKEN = os.getenv('TELEGRAM_TOKEN')

# Enable logging
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)

logger = logging.getLogger(__name__)


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Sends a welcome message when the /start command is issued."""
    user = update.effective_user
    await update.message.reply_html(
        rf'Hai {user.mention_html()}! Selamat datang di bot pengingat pribadi Anda. '
        'Ketik /help untuk melihat daftar perintah yang tersedia.'
    )


async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Sends a list of available commands when the /help command is issued."""
    help_text = (
        "Berikut adalah daftar perintah yang bisa Anda gunakan:\n\n"
        "<b>Manajemen Jadwal</b>\n"
        "/tambahjadwal <nama> <dd-mm-yyyy hh:mm> - Menambah jadwal baru\n"
        "/lihatjadwal - Melihat semua jadwal Anda\n\n"
        "<b>Manajemen Tugas</b>\n"
        "/tambahtugas <nama> <dd-mm-yyyy> - Menambah tugas baru\n"
        "/lihattugas - Melihat semua tugas Anda\n"
        "/tugasselesai <id> - Menandai tugas selesai\n\n"
        "<b>Manajemen Keuangan</b>\n"
        "/pemasukan <jumlah> <deskripsi> - Mencatat pemasukan\n"
        "/pengeluaran <jumlah> <deskripsi> - Mencatat pengeluaran\n"
        "/lihatkeuangan - Melihat ringkasan keuangan\n"
    )
    await update.message.reply_html(help_text)

async def tambah_jadwal(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Adds a new schedule."""
    user_id = update.effective_user.id
    # expecting format: /tambahjadwal Event Name dd-mm-yyyy hh:mm
    try:
        parts = context.args
        if len(parts) < 2:
            await update.message.reply_text(
                "Format salah. Gunakan: /tambahjadwal <nama_kegiatan> <dd-mm-yyyy hh:mm>"
            )
            return

        datetime_str = f"{parts[-2]} {parts[-1]}"
        event_name = " ".join(parts[:-2])

        if not event_name:
            await update.message.reply_text(
                "Nama kegiatan tidak boleh kosong."
            )
            return

        event_time = datetime.strptime(datetime_str, "%d-%m-%Y %H:%M")

        database.add_schedule(user_id, event_name, event_time)
        await update.message.reply_text(f"Jadwal '{event_name}' pada {event_time.strftime('%d %B %Y, %H:%M')} berhasil ditambahkan.")

    except (IndexError, ValueError) as e:
        logger.error(f"Error parsing tambah_jadwal: {e}")
        await update.message.reply_text(
            "Format tanggal atau waktu salah. Pastikan formatnya adalah <dd-mm-yyyy hh:mm>."
        )

async def lihat_jadwal(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Shows upcoming schedules."""
    user_id = update.effective_user.id
    schedules = database.get_schedules(user_id)

    if not schedules:
        await update.message.reply_text("Anda tidak memiliki jadwal mendatang.")
        return

    message = "<b>Jadwal Anda yang akan datang:</b>\n\n"
    for schedule_item in schedules:
        # Unpack tuple, assuming structure (id, event_name, event_time_str)
        item_id, event_name, event_time_str = schedule_item
        # Convert string from DB to datetime object
        event_time = datetime.fromisoformat(event_time_str)
        message += f"<b>ID:</b> {item_id}\n"
        message += f"<b>Acara:</b> {event_name}\n"
        message += f"<b>Waktu:</b> {event_time.strftime('%A, %d %B %Y, %H:%M')}\n\n"

    await update.message.reply_html(message)


async def tambah_tugas(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Adds a new task."""
    user_id = update.effective_user.id
    # expecting format: /tambahtugas Task Name dd-mm-yyyy
    try:
        parts = context.args
        if len(parts) < 2:
            await update.message.reply_text("Format salah. Gunakan: /tambahtugas <nama_tugas> <dd-mm-yyyy>")
            return

        due_date_str = parts[-1]
        task_name = " ".join(parts[:-1])

        if not task_name:
            await update.message.reply_text("Nama tugas tidak boleh kosong.")
            return

        due_date = datetime.strptime(due_date_str, "%d-%m-%Y").date()
        database.add_task(user_id, task_name, due_date)
        await update.message.reply_text(f"Tugas '{task_name}' dengan deadline {due_date.strftime('%d %B %Y')} berhasil ditambahkan.")

    except (IndexError, ValueError):
        await update.message.reply_text("Format tanggal salah. Pastikan formatnya adalah <dd-mm-yyyy>.")

async def lihat_tugas(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Shows pending tasks."""
    user_id = update.effective_user.id
    tasks = database.get_tasks(user_id)

    if not tasks:
        await update.message.reply_text("Anda tidak memiliki tugas yang tertunda.")
        return

    message = "<b>Tugas Anda yang belum selesai:</b>\n\n"
    for task_item in tasks:
        item_id, task_name, due_date_str = task_item
        due_date = datetime.fromisoformat(due_date_str).date()
        message += f"<b>ID:</b> {item_id}\n"
        message += f"<b>Tugas:</b> {task_name}\n"
        message += f"<b>Deadline:</b> {due_date.strftime('%A, %d %B %Y')}\n\n"

    await update.message.reply_html(message)

async def tugas_selesai(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Marks a task as complete."""
    user_id = update.effective_user.id
    try:
        task_id = int(context.args[0])
        if database.complete_task(task_id, user_id):
            await update.message.reply_text(f"Tugas dengan ID {task_id} telah ditandai selesai.")
        else:
            await update.message.reply_text(f"Tidak dapat menemukan tugas dengan ID {task_id} atau tugas tersebut bukan milik Anda.")
    except (IndexError, ValueError):
        await update.message.reply_text("Format salah. Gunakan: /tugasselesai <id_tugas>")


async def pemasukan(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Adds an income transaction."""
    user_id = update.effective_user.id
    try:
        amount = float(context.args[0])
        description = " ".join(context.args[1:])
        database.add_transaction(user_id, 'income', amount, description)
        await update.message.reply_text(f"Pemasukan sebesar {amount:,.2f} untuk '{description}' berhasil dicatat.")
    except (IndexError, ValueError):
        await update.message.reply_text("Format salah. Gunakan: /pemasukan <jumlah> <deskripsi>")

async def pengeluaran(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Adds an expense transaction."""
    user_id = update.effective_user.id
    try:
        amount = float(context.args[0])
        description = " ".join(context.args[1:])
        database.add_transaction(user_id, 'expense', amount, description)
        await update.message.reply_text(f"Pengeluaran sebesar {amount:,.2f} untuk '{description}' berhasil dicatat.")
    except (IndexError, ValueError):
        await update.message.reply_text("Format salah. Gunakan: /pengeluaran <jumlah> <deskripsi>")

async def lihat_keuangan(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Shows a summary of finances."""
    user_id = update.effective_user.id
    finances = database.get_finances(user_id)

    if not finances:
        await update.message.reply_text("Anda belum memiliki catatan keuangan.")
        return

    total_income = 0
    total_expense = 0

    for trans_type, amount, _, _ in finances:
        if trans_type == 'income':
            total_income += amount
        else:
            total_expense += amount

    balance = total_income - total_expense

    message = (
        f"<b>Ringkasan Keuangan Anda:</b>\n\n"
        f"<b>Total Pemasukan:</b> Rp {total_income:,.2f}\n"
        f"<b>Total Pengeluaran:</b> Rp {total_expense:,.2f}\n"
        f"<b>Saldo Akhir:</b> Rp {balance:,.2f}\n"
    )

    await update.message.reply_html(message)


async def check_reminders(app: Application):
    """Checks for due schedules and tasks and sends reminders."""
    bot = app.bot

    # Check for due schedules
    due_schedules = database.get_due_schedules()
    for schedule_id, user_id, event_name, event_time_str in due_schedules:
        event_time = datetime.fromisoformat(event_time_str)
        message = f"🔔 PENGINGAT JADWAL: Jangan lupa, Anda memiliki jadwal '{event_name}' sekarang pada {event_time.strftime('%H:%M')}!"
        try:
            await bot.send_message(chat_id=user_id, text=message)
            database.mark_schedule_reminded(schedule_id)
            logger.info(f"Sent schedule reminder for schedule ID {schedule_id} to user {user_id}")
        except Exception as e:
            logger.error(f"Failed to send schedule reminder to user {user_id}: {e}")

    # Check for due tasks
    due_tasks = database.get_due_tasks()
    for task_id, user_id, task_name in due_tasks:
        message = f"🔔 PENGINGAT TUGAS: Jangan lupa, tugas '{task_name}' jatuh tempo hari ini!"
        try:
            await bot.send_message(chat_id=user_id, text=message)
            database.mark_task_reminded(task_id)
            logger.info(f"Sent task reminder for task ID {task_id} to user {user_id}")
        except Exception as e:
            logger.error(f"Failed to send task reminder to user {user_id}: {e}")


def main() -> None:
    """Start the bot."""
    # Initialize database on startup
    database.initialize_database()

    if not TELEGRAM_TOKEN:
        logger.error("TELEGRAM_TOKEN tidak ditemukan. Silakan atur di file .env")
        return

    # Create the Application and pass it your bot's token.
    application = ApplicationBuilder().token(TELEGRAM_TOKEN).build()

    # Initialize scheduler
    scheduler = AsyncIOScheduler(timezone="Asia/Jakarta")
    scheduler.add_job(check_reminders, 'interval', minutes=1, args=[application])
    scheduler.start()

    logger.info("Scheduler started. Checking for reminders every minute.")

    # General commands
    application.add_handler(CommandHandler("start", start))
    application.add_handler(CommandHandler("help", help_command))

    # Schedule handlers
    application.add_handler(CommandHandler("tambahjadwal", tambah_jadwal))
    application.add_handler(CommandHandler("lihatjadwal", lihat_jadwal))

    # Task handlers
    application.add_handler(CommandHandler("tambahtugas", tambah_tugas))
    application.add_handler(CommandHandler("lihattugas", lihat_tugas))
    application.add_handler(CommandHandler("tugasselesai", tugas_selesai))

    # Finance handlers
    application.add_handler(CommandHandler("pemasukan", pemasukan))
    application.add_handler(CommandHandler("pengeluaran", pengeluaran))
    application.add_handler(CommandHandler("lihatkeuangan", lihat_keuangan))


    # Run the bot until the user presses Ctrl-C
    logger.info("Bot sedang berjalan...")
    try:
        application.run_polling()
    finally:
        scheduler.shutdown()
        logger.info("Scheduler shut down.")


if __name__ == '__main__':
    main()
