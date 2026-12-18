import asyncio
from video_api import generate_video, generate_text_video
from image_prompt import generate_image_prompt









































import os
import logging

from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import (
    Application, CommandHandler, CallbackQueryHandler,
    MessageHandler, ContextTypes, filters
)

from config import BOT_TOKEN, ADMIN_IDS
from telegram.request import HTTPXRequest
from database import init_db, register_user, get_balance, save_job, get_user_jobs, get_stats, get_all_users, get_user_info
from billing import init_billing, grant_credits, spend_credit, refund_credit, get_credit_history
from video_processor import check_video_file, check_image_file, check_video_size, check_image_size, get_file_size_mb

logging.basicConfig(level=logging.INFO)

UPLOAD_DIR = "uploads"
os.makedirs(UPLOAD_DIR, exist_ok=True)


TEMPLATES = {
    "anime": [
        "Magic Awakening", "Fantasy Warrior",
        "Anime Transformation", "Dragon Power",
        "Magic Aura", "Anime Hero",
        "Mystic World", "Cyber Anime",
        "Fantasy Princess", "Anime Cinematic"
    ],
    "movie": [
        "Hollywood Intro", "Epic Hero Scene",
        "Slow Motion Movie", "Cinematic Portrait",
        "Action Movie Style", "Golden Hour",
        "Dark Cinematic", "Movie Trailer",
        "Epic Journey", "Film Look"
    ],
    "real": [
        "Natural Head Movement", "Gentle Smile",
        "Hair Breeze", "Walking Motion",
        "Camera Zoom", "Portrait Animation",
        "Wind Effect", "Natural Blink",
        "Soft Camera Move", "Realistic Cinematic"
    ],
    "dance": [
        "Dance Motion", "Music Video",
        "Stage Performance", "Neon Dance",
        "Slow Dance", "Rhythm Motion",
        "Concert Lights", "Street Dance",
        "Pop Music Style", "Cinematic Dance"
    ],
    "nature": [
        "Forest Adventure", "Ocean Breeze",
        "Waterfall Scene", "Mountain Journey",
        "Sunset Travel", "Rainy Day",
        "Flower Breeze", "Magical Forest",
        "Beach Cinematic", "Nature Documentary"
    ]
}


CATEGORIES = {
    "anime": "Anime / Fantasy",
    "movie": "Cinematic / Movie",
    "real": "Realistic Motion",
    "dance": "Dance / Music",
    "nature": "Nature / Travel"
}


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    print("START COMMAND RECEIVED")

    try:
        user = update.effective_user
        register_user(user.id, user.username)
        balance = get_balance(user.id)

        keyboard = [
            [InlineKeyboardButton("Text to Video", callback_data="text_video")],
            [InlineKeyboardButton("Image to Video", callback_data="image_video")],
            [InlineKeyboardButton("✨ AI Image → Prompt → Video", callback_data="ai_image_video")],
            [InlineKeyboardButton("🎬 My Movie Face Swap", callback_data="movie_swap")]
        ]
        await update.message.reply_text(
            f"Welcome to My Video AI!\n\n"
            f"Your Credits: {balance}\n\n"
            "Select a feature:",
            reply_markup=InlineKeyboardMarkup(keyboard)
        )

        print("START MESSAGE SENT")

    except Exception as e:
        print("START ERROR:", repr(e))
        await update.message.reply_text(
            "Sorry, an error occurred. Please try again."
        )

async def myid_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        f"Your Telegram ID: {update.effective_user.id}"
    )


async def balance_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    register_user(user.id, user.username)
    balance = get_balance(user.id)

    await update.message.reply_text(
        f"Your current balance: {balance} credits"
    )


async def addcredits_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    print("DEBUG ARGS:", context.args)
    if user_id not in ADMIN_IDS:
        await update.message.reply_text("Access denied.")
        return

    if len(context.args) != 2:
        await update.message.reply_text(
            "Usage: /addcredits USER_ID AMOUNT"
        )
        return

    try:
        target_id = int(context.args[0])
        amount = int(context.args[1])
    except ValueError:
        await update.message.reply_text("Please enter valid numbers.")
        return

    if amount <= 0 or amount > 10000:
        await update.message.reply_text("Amount must be 1-10000.")
        return

    success = grant_credits(
        target_id,
        amount,
        description="Admin credit grant"
    )

    if success:
        await update.message.reply_text(
            f"Added {amount} credits to user {target_id}."
        )
    else:
        await update.message.reply_text(
            "User not found. Ask them to start the bot first."
        )

async def refund_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id

    if user_id not in ADMIN_IDS:
        await update.message.reply_text("Access denied.")
        return

    if len(context.args) != 1:
        await update.message.reply_text(
            "Usage: /refund USER_ID"
        )
        return

    try:
        target_id = int(context.args[0])
    except ValueError:
        await update.message.reply_text("Invalid User ID.")
        return

    success = refund_credit(
        target_id,
        description="Admin approved refund"
    )

    if success:
        await update.message.reply_text(
            f"Refund successful for user {target_id}."
        )
    else:
        await update.message.reply_text(
            "Refund failed or user not found."
        )
async def history_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    rows = get_credit_history(user_id)

    if not rows:
        await update.message.reply_text(
            "No credit transactions found."
        )
        return

    text = "YOUR CREDIT HISTORY\n\n"

    for amount, kind, description, created_at in rows:
        text += (
            f"Type: {kind}\n"
            f"Amount: {amount:+d} credits\n"
            f"Description: {description or '-'}\n"
            f"Date: {created_at}\n\n"
        )

    await update.message.reply_text(text)

async def jobs_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    rows = get_user_jobs(user_id)

    if not rows:
        await update.message.reply_text(
            "No video jobs found yet."
        )
        return

    message = "YOUR VIDEO JOB HISTORY\n\n"

    for job_id, template, status, created_at in rows:
        message += (
            f"Job ID: {job_id}\n"
            f"Template: {template}\n"
            f"Status: {status}\n"
            f"Date: {created_at}\n\n"
        )

    await update.message.reply_text(message)
    await update.message.reply_text(text)
async def stats_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id

    if user_id not in ADMIN_IDS:
        await update.message.reply_text("Admin only command.")
        return

    users, jobs, credits = get_stats()

    await update.message.reply_text(
        "ADMIN DASHBOARD\n\n"
        f"Total Users: {users}\n"
        f"Total Video Jobs: {jobs}\n"
        f"Total Remaining Credits: {credits}"
    )
async def checkuser_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.effective_user.id not in ADMIN_IDS:
        await update.message.reply_text("Admin only command.")
        return

    if len(context.args) != 1 or not context.args[0].isdigit():
        await update.message.reply_text("Usage: /checkuser USER_ID")
        return

    target_id = int(context.args[0])
    row = get_user_info(target_id)

    if row is None:
        await update.message.reply_text("User not found.")
        return

    uid, username, credits, joined_at = row
    await update.message.reply_text(
        "USER ACCOUNT\n\n"
        f"User ID: {uid}\n"
        f"Username: @{username or '-'}\n"
        f"Credits: {credits}\n"
        f"Joined: {joined_at}"
    )
async def users_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id

    if user_id not in ADMIN_IDS:
        await update.message.reply_text("Admin only command.")
        return

    users = get_all_users(limit=50)

    if not users:
        await update.message.reply_text("No users found.")
        return

    message = "USER MANAGEMENT\n\n"

    for uid, username, credits, joined_at in users:
        message += (
            f"User ID: {uid}\n"
            f"Username: @{username or '-'}\n"
            f"Credits: {credits}\n"
            f"Joined: {joined_at}\n\n"
        )

    await update.message.reply_text(message[:4000])
async def show_categories(message):
    keyboard = [
        [InlineKeyboardButton(name, callback_data=f"cat:{key}")]
        for key, name in CATEGORIES.items()
    ]

    await message.reply_text(
        "Choose a Template Category:",
        reply_markup=InlineKeyboardMarkup(keyboard)
    )


async def button_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()

    data = query.data


    if data == "movie_swap":
        context.user_data["movie_swap_step"] = None
        context.user_data["waiting_image"] = True
        context.user_data.pop("uploaded_image", None)
        context.user_data.pop("selected_template", None)

        await query.message.reply_text(
            "MY VIDEO AI - MOVIE TEMPLATE GALLERY\n\n"
            "Choose a movie style, then upload your portrait photo."
        )
        await show_categories(query.message)

    elif data == "ai_image_video":
        context.user_data["waiting_ai_image"] = True
        context.user_data["waiting_image"] = False
        context.user_data["waiting_text_prompt"] = False
        context.user_data.pop("ai_video_prompt", None)
        context.user_data.pop("ai_uploaded_image", None)

        await query.message.reply_text(
            "AI IMAGE → PROMPT → VIDEO\n\n"
            "Please upload your image.\n"
            "I will analyze it and create an English video prompt."
        )

    elif data == "image_video":
        context.user_data["waiting_image"] = True
        await query.message.reply_text("Please send your photo.")

    elif data == "text_video":
        context.user_data["waiting_text_prompt"] = True
        await query.message.reply_text(
            "TEXT TO VIDEO DEMO\n\n"
            "Please send your video prompt.\n"
            "Example: A beautiful fantasy castle floating above the clouds."
        )

    elif data in ("templates", "back_categories"):
        await show_categories(query.message)

    elif data.startswith("cat:"):
        category = data.split(":")[1]

        if category not in TEMPLATES:
            return

        names = TEMPLATES[category]
        keyboard = []

        for i in range(0, 10, 2):
            keyboard.append([
                InlineKeyboardButton(
                    names[i],
                    callback_data=f"tpl:{category}:{i}"
                ),
                InlineKeyboardButton(
                    names[i + 1],
                    callback_data=f"tpl:{category}:{i+1}"
                )
            ])

        keyboard.append([
            InlineKeyboardButton(
                "Back",
                callback_data="back_categories"
            )
        ])

        await query.message.reply_text(
            f"{CATEGORIES[category]}\n\nChoose a template:",
            reply_markup=InlineKeyboardMarkup(keyboard)
        )

    elif data.startswith("tpl:"):
        _, category, index = data.split(":")
        index = int(index)

        if category not in TEMPLATES or not 0 <= index < 10:
            return

        template = TEMPLATES[category][index]
        context.user_data["selected_template"] = template

        photo = context.user_data.get("uploaded_image")

        if not photo or not os.path.exists(photo):
            await query.message.reply_text(
                f"Template selected: {template}\n\n"
                "Please upload your portrait photo to continue."
            )
            return

        keyboard = [[
            InlineKeyboardButton(
                "Start Portrait Animation",
                callback_data="run_demo"
            )
        ]]

        await query.message.reply_text(
            f"Template selected: {template}\n\n"
            "Your portrait and template are ready.",
            reply_markup=InlineKeyboardMarkup(keyboard)
        )

    elif data == "ai_prompt_cancel":
        context.user_data["waiting_ai_prompt_edit"] = False
        context.user_data["waiting_ai_image"] = False
        context.user_data.pop("ai_video_prompt", None)
        context.user_data.pop("ai_uploaded_image", None)

        await query.message.reply_text(
            "AI Image-to-Video cancelled. No credits were deducted."
        )

    elif data == "ai_prompt_generate":
        photo = context.user_data.get("ai_uploaded_image")
        prompt = context.user_data.get("ai_video_prompt")

        if not photo or not os.path.isfile(photo) or not prompt:
            await query.message.reply_text(
                "Image or prompt is missing. Please start again."
            )
            return

        user_id = update.effective_user.id

        if get_balance(user_id) < 1:
            await query.message.reply_text(
                "Not enough credits. You need 1 credit."
            )
            return

        if not spend_credit(user_id, "AI Image Prompt-to-Video"):
            await query.message.reply_text("Not enough credits.")
            return

        context.user_data["waiting_ai_prompt_edit"] = False
        status_message = await query.message.reply_text(
            "WAN 2.2 is generating your AI video. Please wait..."
        )

        credit_charged = True

        try:
            result = await asyncio.to_thread(
                generate_video, photo, prompt
            )

            if not result.get("success"):
                refund_credit(user_id, "AI Image-to-Video generation failed")
                credit_charged = False

                error_text = str(result.get("error", "Unknown error"))

                save_job(
                    user_id,
                    "AI IMAGE: " + prompt[:180],
                    status="wan_failed"
                )

                if any(code in error_text for code in (
                    "exceeded your free ZeroGPU quota",
                    "FREE_ZERO_GPU_QUOTA_EXHAUSTED",
                    "FREE_ZERO_GPU_RUNS_EXHAUSTED"
                )):
                    message = (
                        "FREE VIDEO QUOTA USED UP\\n\\n"
                        "Please try again after the provider quota resets.\\n"
                        "No credits were deducted."
                    )
                else:
                    message = (
                        "Video generation failed.\\n"
                        f"Reason: {error_text[:300]}\\n"
                        "No credits were deducted."
                    )

                await status_message.edit_text(message)
                return

            video_path = result.get("video_path")

            if not video_path or not os.path.isfile(video_path):
                refund_credit(user_id, "AI Image-to-Video output missing")
                credit_charged = False

                save_job(
                    user_id,
                    "AI IMAGE: " + prompt[:180],
                    status="wan_failed"
                )

                await status_message.edit_text(
                    "Video file was not found. No credits were deducted."
                )
                return

            save_job(
                user_id,
                "AI IMAGE: " + prompt[:180],
                status="wan_success"
            )

            await status_message.edit_text(
                "Video generated successfully! Sending your video..."
            )

            with open(video_path, "rb") as video_file:
                await query.message.reply_video(
                    video=video_file,
                    caption=(
                        "My Video AI | AI Image-to-Video\\n"
                        "Generated with Wan 2.2.\\n"
                        f"1 credit used. Remaining credits: {get_balance(user_id)}"
                    )
                )

        except Exception:
            if credit_charged:
                refund_credit(user_id, "AI Image-to-Video generation failed")

            logging.exception("AI Image-to-Video error")

            save_job(
                user_id,
                "AI IMAGE: " + prompt[:180],
                status="wan_failed"
            )

            await status_message.edit_text(
                "Something went wrong.\\n"
                "No credits were deducted."
            )

    elif data == "run_demo":
        template = context.user_data.get("selected_template")
        photo = context.user_data.get("uploaded_image")

        if not template or not photo or not os.path.exists(photo):
            await query.message.reply_text(
                "Please upload a photo and select a template first."
            )
            return

        user_id = update.effective_user.id
        if get_balance(user_id) < 1:
            await query.message.reply_text(
                "Not enough credits. You need 1 credit to generate a video."
            )
            return

        if not spend_credit(user_id, "Image-to-Video"):
            await query.message.reply_text("Not enough credits. Please try again after adding credits.")
            return
        credit_charged = True

        status_message = await query.message.reply_text(
            "WAN 2.2 is generating your video. Please wait..."
        )

        try:
            prompt = (
                f"{template}, cinematic animation, natural smooth motion, "
                "gentle camera movement, preserve the original subject."
            )

            result = await asyncio.to_thread(
                generate_video, photo, prompt
            )

            if not result.get("success"):
                refund_credit(user_id, "Image-to-Video generation failed")
                credit_charged = False
                save_job(
                    update.effective_user.id,
                    template,
                    status="wan_failed"
                )
                error_text = str(result.get("error", "Unknown error"))

                if any(code in error_text for code in ("exceeded your free ZeroGPU quota", "FREE_ZERO_GPU_QUOTA_EXHAUSTED", "FREE_ZERO_GPU_RUNS_EXHAUSTED")):
                    user_message = (
                        "FREE VIDEO QUOTA USED UP\n\n"
                        "Hugging Face free video quota is temporarily exhausted.\n"
                        "Please try again after the waiting period shown by the provider.\n\n"
                        "No credits were deducted."
                    )
                else:
                    user_message = (
                        "Video generation failed.\n\n"
                        f"Reason: {error_text}\n"
                        "No credits were deducted."
                    )

                await status_message.edit_text(user_message)
                return

            video_path = result.get("video_path")

            if not video_path or not os.path.isfile(video_path):
                refund_credit(user_id, "Image-to-Video output missing")
                credit_charged = False
                save_job(
                    update.effective_user.id,
                    template,
                    status="wan_failed"
                )
                await status_message.edit_text(
                    "Video file was not found. No credits were deducted."
                )
                return

            save_job(
                update.effective_user.id,
                template,
                status="wan_success"
            )

            await status_message.edit_text(
                "Video generated successfully! Sending your video..."
            )

            with open(video_path, "rb") as video_file:
                await query.message.reply_video(
                    video=video_file,
                    caption=(
                        f"My Video AI | {template}\n"
                        "Generated with Wan 2.2.\n"
                        f"1 credit used. Remaining credits: {get_balance(user_id)}"
                    ),
                )

        except Exception as e:
            if credit_charged:
                refund_credit(user_id, "Image-to-Video generation failed")
                credit_charged = False
            logging.exception("Wan 2.2 generation error")
            save_job(
                update.effective_user.id,
                template,
                status="wan_failed"
            )
            await status_message.edit_text(
                "Something went wrong while generating the video.\n"
                "No credits were deducted."
            )

async def movie_video_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if context.user_data.get("movie_swap_step") != "waiting_video":
        return

    video = update.message.video

    if video.file_size and video.file_size > 50 * 1024 * 1024:
        await update.message.reply_text(
            "Video is too large. Please send a smaller video."
        )
        return

    filename = f"{update.effective_user.id}_{video.file_unique_id}.mp4"
    path = os.path.join(UPLOAD_DIR, filename)

    file = await context.bot.get_file(video.file_id)
    await file.download_to_drive(path)

    context.user_data["movie_swap_video"] = path
    context.user_data["movie_swap_step"] = "waiting_face"

    await update.message.reply_text(
        "Movie uploaded successfully!\n\n"
        "Step 2: Please send your face photo."
    )
async def photo_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if context.user_data.get("movie_swap_step") == "waiting_face":
        photo = update.message.photo[-1]
        file = await context.bot.get_file(photo.file_id)

        filename = f"{update.effective_user.id}_movie_face_{photo.file_unique_id}.jpg"
        path = os.path.join(UPLOAD_DIR, filename)

        await file.download_to_drive(path)

        if not check_image_size(path):
            os.remove(path)
            await update.message.reply_text(
                "Image is invalid or too large! Maximum size is 20 MB."
            )
            return

        context.user_data["movie_swap_photo"] = path
        context.user_data["movie_swap_step"] = "ready"

        await update.message.reply_text(
            "MOVIE FACE SWAP DEMO\\n\\n"
            "Movie Video: Uploaded OK\\n"
            "Face Photo: Uploaded OK\\n\\n"
            "Both files are ready.\\n"
            "AI Face Swap Engine is not connected yet."
        )
        return

    if context.user_data.get("waiting_ai_image"):
        photo = update.message.photo[-1]
        file = await context.bot.get_file(photo.file_id)

        filename = f"{update.effective_user.id}_ai_{photo.file_unique_id}.jpg"
        path = os.path.join(UPLOAD_DIR, filename)

        await file.download_to_drive(path)

        if not check_image_size(path):
            os.remove(path)
            await update.message.reply_text(
                "Image is invalid or too large! Maximum size is 20 MB."
            )
            return

        status_message = await update.message.reply_text(
            "Analyzing your image with AI. Please wait..."
        )

        try:
            result = await asyncio.to_thread(
                generate_image_prompt, path
            )

            if not result.get("success"):
                await status_message.edit_text(
                    "Image analysis failed. Please try another image.\n"
                    f"Reason: {result.get('error', 'Unknown error')}"
                )
                return

            prompt = result["prompt"]
            context.user_data["ai_uploaded_image"] = path
            context.user_data["ai_video_prompt"] = prompt
            context.user_data["waiting_ai_image"] = False
            context.user_data["waiting_ai_prompt_edit"] = True

            keyboard = [[
                InlineKeyboardButton(
                    "Generate Video",
                    callback_data="ai_prompt_generate"
                ),
                InlineKeyboardButton(
                    "Cancel",
                    callback_data="ai_prompt_cancel"
                )
            ]]

            await status_message.edit_text(
                "IMAGE ANALYSIS COMPLETE\n\n"
                f"Image description: {result['caption']}\n\n"
                "ENGLISH VIDEO PROMPT:\n\n"
                f"{prompt}\n\n"
                "You can send an edited prompt as a text message, "
                "or press Generate Video.",
                reply_markup=InlineKeyboardMarkup(keyboard)
            )

        except Exception as e:
            logging.exception("AI image analysis failed")
            await status_message.edit_text(
                "AI image analysis failed. Please try again.\n"
                f"Error: {str(e)[:300]}"
            )

        return

    if not context.user_data.get("waiting_image"):
        await update.message.reply_text(
            "Please select Image to Video first using /start."
        )
        return

    photo = update.message.photo[-1]
    file = await context.bot.get_file(photo.file_id)

    filename = f"{update.effective_user.id}_{photo.file_unique_id}.jpg"
    path = os.path.join(UPLOAD_DIR, filename)

    await file.download_to_drive(path)

    if not check_image_size(path):
        os.remove(path)
        await update.message.reply_text(
            "Image is invalid or too large! Maximum size is 20 MB."
        )
        return

    context.user_data["waiting_image"] = False
    context.user_data["uploaded_image"] = path

    keyboard = [[
        InlineKeyboardButton(
            "Browse Templates",
            callback_data="templates"
        )
    ]]

    await update.message.reply_text(
        "Photo uploaded successfully!\\n\\nChoose your template.",
        reply_markup=InlineKeyboardMarkup(keyboard)
    )


async def text_prompt_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if context.user_data.get("waiting_ai_prompt_edit"):
        prompt = (update.message.text or "").strip()

        if not prompt:
            await update.message.reply_text("Please send a valid prompt.")
            return

        if len(prompt) > 1000:
            await update.message.reply_text(
                "Prompt is too long. Maximum 1000 characters."
            )
            return

        context.user_data["ai_video_prompt"] = prompt

        keyboard = [[
            InlineKeyboardButton(
                "Generate Video",
                callback_data="ai_prompt_generate"
            ),
            InlineKeyboardButton(
                "Cancel",
                callback_data="ai_prompt_cancel"
            )
        ]]

        await update.message.reply_text(
            "UPDATED VIDEO PROMPT:\\n\\n"
            f"{prompt}\\n\\n"
            "Press Generate Video or send another edit.",
            reply_markup=InlineKeyboardMarkup(keyboard)
        )
        return

    if not context.user_data.get("waiting_text_prompt"):
        return

    prompt = (update.message.text or "").strip()

    if not prompt:
        await update.message.reply_text("Please send a valid prompt.")
        return

    if len(prompt) > 1000:
        await update.message.reply_text(
            "Prompt is too long. Maximum 1000 characters."
        )
        return

    user_id = update.effective_user.id
    if get_balance(user_id) < 1:
        await update.message.reply_text(
            "Not enough credits. You need 1 credit to generate a video."
        )
        return

    context.user_data["waiting_text_prompt"] = False

    if not spend_credit(user_id, "Text-to-Video"):
        await update.message.reply_text("Not enough credits. Please try again after adding credits.")
        return
    credit_charged = True

    status_message = await update.message.reply_text(
        "LTX Text-to-Video is generating your video. Please wait..."
    )

    try:
        result = await asyncio.to_thread(
            generate_text_video, prompt
        )

        if not result.get("success"):
            refund_credit(user_id, "Text-to-Video generation failed")
            credit_charged = False
            save_job(
                update.effective_user.id,
                "TEXT: " + prompt,
                status="ltx_failed"
            )
            error_text = str(result.get("error", "Unknown error"))

            if any(code in error_text for code in ("exceeded your free ZeroGPU quota", "FREE_ZERO_GPU_QUOTA_EXHAUSTED", "FREE_ZERO_GPU_RUNS_EXHAUSTED")):
                user_message = (
                    "FREE VIDEO QUOTA USED UP\n\n"
                    "Hugging Face free video quota is temporarily exhausted.\n"
                    "Please try again after the waiting period shown by the provider.\n\n"
                    "No credits were deducted."
                )
            else:
                user_message = (
                    "Text-to-Video generation failed.\n\n"
                    f"Reason: {error_text}\n"
                    "No credits were deducted."
                )

            await status_message.edit_text(user_message)
            return

        video_path = result.get("video_path")

        if not video_path or not os.path.isfile(video_path):
            refund_credit(user_id, "Text-to-Video output missing")
            credit_charged = False
            save_job(
                update.effective_user.id,
                "TEXT: " + prompt,
                status="ltx_failed"
            )
            await status_message.edit_text(
                "Generated video file was not found. "
                "No credits were deducted."
            )
            return

        save_job(
            update.effective_user.id,
            "TEXT: " + prompt,
            status="ltx_success"
        )

        await status_message.edit_text(
            "Text-to-Video generated successfully! Sending your video..."
        )

        with open(video_path, "rb") as video_file:
            await update.message.reply_video(
                video=video_file,
                caption=(
                    "My Video AI | Text-to-Video\n"
                    "Generated with LTX Video.\n"
                    f"1 credit used. Remaining credits: {get_balance(user_id)}"
                )
            )

    except Exception:
        if credit_charged:
            refund_credit(user_id, "Text-to-Video generation failed")
            credit_charged = False
        logging.exception("LTX Text-to-Video error")
        save_job(
            update.effective_user.id,
            "TEXT: " + prompt,
            status="ltx_failed"
        )
        await status_message.edit_text(
            "Something went wrong while generating the video.\n"
            "No credits were deducted."
        )


def main():
    init_db()
    init_billing()

    if not BOT_TOKEN:
        raise ValueError("BOT_TOKEN is missing!")

    request = HTTPXRequest(
        connection_pool_size=10,
        connect_timeout=60,
        read_timeout=60,
        write_timeout=60,
        pool_timeout=60,
        httpx_kwargs={"trust_env": False}
    )

    app = (
        Application.builder()
        .token(BOT_TOKEN)
        .request(request)
        .build()
    )
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("myid", myid_command))
    app.add_handler(CommandHandler("balance", balance_command))
    app.add_handler(CommandHandler("addcredits", addcredits_command))
    app.add_handler(CommandHandler("refund", refund_command))
    app.add_handler(CommandHandler("history", history_command))
    app.add_handler(CommandHandler("jobs", jobs_command))
    app.add_handler(CommandHandler("stats", stats_command))
    app.add_handler(CommandHandler("users", users_command))
    app.add_handler(CommandHandler("checkuser", checkuser_command))
    app.add_handler(CallbackQueryHandler(button_handler))
    app.add_handler(MessageHandler(filters.VIDEO, movie_video_handler))
    app.add_handler(MessageHandler(filters.PHOTO, photo_handler))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, text_prompt_handler))

    print("My Video AI is running...")
    app.run_polling()


if __name__ == "__main__":
    main()
