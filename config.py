import os
from dotenv import load_dotenv

# Загружаем переменные из .env
load_dotenv()

# Токен группы VK
VK_TOKEN = os.getenv('VK_TOKEN')

# ID вашего сообщества (например, -123456789, если ID группы 123456789)
GROUP_ID = -46574281  # Замените на ID вашей группы

# Временной пояс Самары (SAMT, UTC+4)
TIMEZONE_OFFSET = 4