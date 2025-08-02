import os
import random
import logging
from typing import Optional
from pathlib import Path
import pytz
from aiogram import Bot
from aiogram.types import FSInputFile
from apscheduler.schedulers.asyncio import AsyncIOScheduler
from apscheduler.triggers.cron import CronTrigger

logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    level=logging.INFO
)
logger = logging.getLogger(__name__)

class PostScheduler:
    def __init__(self, bot: Bot, channel_id: str | int, base_dir: str = "data"):
        self.bot = bot
        self.channel_id = channel_id
        self.base_dir = base_dir
        self.scheduler = AsyncIOScheduler(timezone=pytz.timezone("Europe/Moscow"))
        self.schedule_config = {
            "09:00": "small",   # 9:00
            "15:44": "small",  # 13:00
            "18:00": "large",  # 18:00
            "20:00": "medium"  # 20:00
        }

    async def _find_random_file(self, dir_path: str, extension: str) -> Optional[str]:
        """Находит случайный файл с указанным расширением в директории."""
        files = [f for f in os.listdir(dir_path) if f.endswith(extension)]
        return os.path.join(dir_path, random.choice(files)) if files else None

    async def send_post(self, post_dir: str):
        """Отправляет изображение + текст в канал."""
        full_path = os.path.join(self.base_dir, post_dir)
        logger.info(f"Поиск контента в {full_path}")

        if not os.path.exists(full_path):
            logger.error(f"Директория {full_path} не найдена!")
            return

        # 1. Ищем случайное изображение
        image_path = await self._find_random_file(full_path, (".jpg", ".png", ".webp"))
        if not image_path:
            logger.error(f"Нет изображений в {full_path}!")
            return

        # 2. Ищем соответствующий текстовик
        text_path = Path(image_path).with_suffix(".txt")
        if not os.path.exists(text_path):
            logger.error(f"Нет текстового файла для {image_path}!")
            return

        # 3. Читаем текст
        with open(text_path, "r", encoding="utf-8") as f:
            caption = f.read().strip()

        # 4. Отправляем в канал
        try:
            await self.bot.send_photo(
                chat_id=self.channel_id,
                photo=FSInputFile(image_path),  # Changed from InputFile to FSInputFile
                caption=caption,
                parse_mode="Markdown"
            )
            logger.info(f"Опубликовано: {image_path} + текст")
        except Exception as e:
            logger.error(f"Ошибка отправки: {e}", exc_info=True)

    def setup_schedule(self):
        """Настраивает расписание публикаций."""
        logger.info("Настройка расписания...")
        for time_str, post_dir in self.schedule_config.items():
            hour, minute = map(int, time_str.split(":"))
            self.scheduler.add_job(
                self.send_post,
                trigger=CronTrigger(hour=hour, minute=minute, timezone="Europe/Moscow"),
                args=(post_dir,),
                name=f"post_at_{hour}:00"
            )
        logger.info(f"Расписание: {self.schedule_config}")
        self.scheduler.start()