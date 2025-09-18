import vk_api
from vk_api.bot_longpoll import VkBotLongPoll, VkBotEventType
from vk_api.keyboard import VkKeyboard, VkKeyboardColor
from vk_api.utils import get_random_id
import datetime
import time
import logging
from config import VK_TOKEN, GROUP_ID, TIMEZONE_OFFSET

# Настройка логирования
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

# Инициализация сессии
vk_session = vk_api.VkApi(token=VK_TOKEN)
longpoll = VkBotLongPoll(vk_session, group_id=abs(GROUP_ID))
vk = vk_session.get_api()

# Состояния пользователей (user_id: state)
user_states = {}

# Пользователи, завершившие диалог
completed_users = set()

# Функция для получения текущего времени в Самаре
def get_samara_time():
    utc_time = datetime.datetime.now(datetime.timezone.utc)
    samara_offset = datetime.timedelta(hours=TIMEZONE_OFFSET)
    samara_time = utc_time + samara_offset
    return samara_time.time()

# Функция для отправки сообщения
def send_message(user_id, message, keyboard=None):
    post = {
        'user_id': user_id,
        'message': message,
        'random_id': get_random_id(),
    }
    if keyboard:
        post['keyboard'] = keyboard.get_keyboard()
    vk.messages.send(**post)

# Функция для создания клавиатуры с кнопками выбора темы
def create_topic_keyboard():
    keyboard = VkKeyboard(one_time=True)
    buttons = [
        ('Автосигнализации 🚨', 'primary'),
        ('Автозвук 🎶', 'primary'),
        ('Тонировка ▪️', 'primary'),
        ('Ремонт авто и ТО 🔧', 'primary'),
        ('Бронепленка 🛡', 'primary'),
        ('Видеорегистратор 📹', 'primary'),
        ('Брелки 📟', 'primary'),
        ('Камеры заднего вида 📷', 'primary'),
        ('Парктроники 🅿️', 'primary'),
        ('Другое ⤵️', 'primary'),
    ]
    for i, (label, color) in enumerate(buttons):
        if i % 2 == 0 and i != 0:
            keyboard.add_line()
        keyboard.add_button(label, color=getattr(VkKeyboardColor, color.upper()))
    return keyboard

# Функция для создания клавиатуры с кнопками выбора филиала
def create_branch_keyboard():
    keyboard = VkKeyboard(one_time=True)
    keyboard.add_button('📍Московское ш., 16 км., 1А', color=VkKeyboardColor.SECONDARY)
    keyboard.add_line()
    keyboard.add_button('📍Фадеева, 51А', color=VkKeyboardColor.SECONDARY)
    return keyboard

# Основной цикл бота с обработкой ошибок
def run_bot():
    while True:
        try:
            logger.info("Запуск LongPoll соединения...")
            for event in longpoll.listen():
                if event.type == VkBotEventType.MESSAGE_NEW and event.from_user:
                    msg = event.object.message['text']
                    user_id = event.object.message['from_id']

                    # Пропускаем исходящие сообщения (от бота)
                    if event.object.message.get('out') == 1:
                        continue

                    # Пропускаем сообщения от пользователей, завершивших диалог
                    if user_id in completed_users:
                        continue

                    user_name = vk.users.get(user_ids=user_id)[0]['first_name']
                    state = user_states.get(user_id, 0)

                    if state == 0:
                        greeting = f"🤝 Здравствуйте, {user_name}! Будем рады решить ваш вопрос\n\nПо какой теме у вас вопрос?"
                        send_message(user_id, greeting, create_topic_keyboard())
                        user_states[user_id] = 1

                    elif state == 1:
                        confirmation = "Информацию приняли 👍🏻\n\n❔Подскажите, какой филиал к вам ближе, чтобы мы адресовали вопрос нужному мастеру\n\n📍Самара, Московское ш., 16 км., 1А - ориентир больница им. В. Д. Середавина и тц Интермебель\n\n📍Самара, Фадеева, 51А - ориентир тц Парк Хаус и Парк Юрия Гагарина"
                        send_message(user_id, confirmation, create_branch_keyboard())
                        user_states[user_id] = 2

                    elif state == 2:
                        current_time = get_samara_time()
                        start_time = datetime.time(9, 0)
                        end_time = datetime.time(19, 0)

                        if start_time <= current_time <= end_time:
                            final_message = "🏃🏻‍♂️‍➡️ Мы ответим вам в ближайшее время. Мастер пока принимает автомобиль по записи\n\n📝 Пока есть время..\n\n❕Можете дополнительно прислать Марку, Модель и Год авто, на который требуется установка\n\n❕Также можете написать название оборудования, которое вы хотерили бы у нас установить, если уже выбрали\n\nЭто поможет мастеру дать максимально полезный для вас ответ\n\n🙂 Спасибо, что написали нам!"
                        else:
                            final_message = "😌 Сейчас все мастера уже дома и ответят вам после 9:00. Мы работаем каждый день без выходных с 9 до 19:00\n\n📝 Пока есть время..\n\n❕Можете дополнительно прислать Марку, Модель и Год авто, на который требуется установка\n\n❕Также можете написать название оборудования, которое вы хотерили бы у нас установить, если уже выбрали\n\nЭто поможет мастеру дать максимально полезный для вас ответ\n\n🙂 Спасибо, что написали нам!"

                        send_message(user_id, final_message)

                        # Завершаем диалог
                        completed_users.add(user_id)
                        if user_id in user_states:
                            del user_states[user_id]

        except Exception as e:
            logger.error(f"Ошибка в LongPoll: {e}")
            logger.info("Переподключение через 10 секунд...")
            time.sleep(10)

if __name__ == "__main__":
    run_bot()