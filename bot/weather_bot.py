import telebot
from telebot import types
import requests
import json
import logging
from datetime import datetime

# Импортируем конфигурацию
from config import Config

# Настройка логирования
logging.basicConfig(
    level=getattr(logging, Config.LOG_LEVEL),
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Создание экземпляра бота
bot = telebot.TeleBot(Config.BOT_TOKEN)

class WeatherService:
    def __init__(self, api_key):
        self.api_key = api_key
        self.base_url = Config.WEATHER_API_URL
    
    def get_weather(self, lat, lon):
        """Получить данные о погоде от Яндекс API"""
        try:
            headers = {
                'X-Yandex-API-Key': self.api_key
            }
            params = {
                'lat': lat,
                'lon': lon,
                'lang': 'ru_RU',
                'limit': 1
            }
            
            logger.info(f"Запрос погоды для координат: {lat}, {lon}")
            
            response = requests.get(
                self.base_url, 
                headers=headers, 
                params=params, 
                timeout=Config.WEATHER_API_TIMEOUT
            )
            
            logger.info(f"Статус ответа API: {response.status_code}")
            
            if response.status_code == 200:
                data = response.json()
                logger.info("Данные погоды успешно получены")
                return data
            else:
                logger.error(f"API Error: {response.status_code} - {response.text}")
                return None
                
        except requests.exceptions.RequestException as e:
            logger.error(f"Request error: {e}")
            return None
        except json.JSONDecodeError as e:
            logger.error(f"JSON decode error: {e}")
            return None

    def get_clothing_recommendations(self, temp, condition, wind_speed, feels_like):
        """Получить рекомендации по одежде на основе погодных условий"""
        
        # Определяем температурную категорию
        if temp >= 25:
            temp_category = "жарко"
        elif temp >= 15:
            temp_category = "тепло"
        elif temp >= 5:
            temp_category = "прохладно"
        elif temp >= -5:
            temp_category = "холодно"
        elif temp >= -15:
            temp_category = "мороз"
        else:
            temp_category = "сильный мороз"
        
        # Основная одежда по температуре
        clothing_recommendations = {
            "жарко": [
                "👕 Футболка или топ",
                "🩳 Шорты или легкие брюки",
                "👡 Открытая обувь"
            ],
            "тепло": [
                "👕 Легкая рубашка или блузка",
                "👖 Джинсы или брюки",
                "👟 Легкая обувь"
            ],
            "прохладно": [
                "🧥 Легкая куртка или ветровка",
                "👕 Длинный рукав",
                "👖 Брюки",
                "👟 Закрытая обувь"
            ],
            "холодно": [
                "🧥 Теплая куртка",
                "🧶 Свитер или толстовка",
                "👖 Утепленные брюки",
                "👢 Теплая обувь"
            ],
            "мороз": [
                "🧥 Зимняя куртка",
                "🧶 Теплый свитер",
                "🧣 Шарф",
                "🧤 Перчатки",
                "🎩 Шапка",
                "👢 Зимняя обувь"
            ],
            "сильный мороз": [
                "🧥 Теплая зимняя куртка",
                "🧶 Термобелье",
                "🧣 Теплый шарф",
                "🧤 Теплые перчатки",
                "🎩 Теплая шапка",
                "👢 Утепленная зимняя обувь"
            ]
        }
        
        clothing = clothing_recommendations.get(temp_category, [])
        
        # Дополнительные рекомендации по погодным условиям
        additional_recommendations = []
        
        condition_lower = condition.lower()
        
        if any(word in condition_lower for word in ['дождь', 'ливень']):
            additional_recommendations.extend([
                "🌂 Зонт",
                "🧥 Водоотталкивающая куртка",
                "👢 Водонепроницаемая обувь"
            ])
        
        if 'снег' in condition_lower:
            additional_recommendations.extend([
                "🌂 Зонт (при мокром снеге)",
                "👢 Непромокаемая обувь"
            ])
        
        if wind_speed > 10:
            additional_recommendations.extend([
                "🧥 Ветровка или ветрозащитная куртка",
                "🧣 Шарф для защиты шеи"
            ])
        
        if feels_like < temp - 5:  # Если ощущается значительно холоднее
            additional_recommendations.append("🧥 Одевайтесь теплее - ощущается холоднее!")
        
        return clothing, additional_recommendations, temp_category

# Создаем экземпляр сервиса погоды
weather_service = WeatherService(Config.YANDEX_WEATHER_API_KEY)

def format_weather_message(weather_data):
    """Форматирование сообщения о погоде"""
    if not weather_data:
        return "❌ Не удалось получить данные о погоде. Попробуйте позже."
    
    try:
        fact = weather_data['fact']
        
        # Основные данные
        temp = fact['temp']
        feels_like = fact['feels_like']
        condition = fact['condition']
        wind_speed = fact['wind_speed']
        pressure = fact['pressure_mm']
        humidity = fact['humidity']
        
        # Получаем рекомендации по одежде
        clothing, additional, temp_category = weather_service.get_clothing_recommendations(
            temp, condition, wind_speed, feels_like
        )
        
        # Словарь для перевода условий погоды
        condition_translations = {
            'clear': '☀️ Ясно',
            'partly-cloudy': '⛅️ Малооблачно',
            'cloudy': '☁️ Облачно',
            'overcast': '🌫 Пасмурно',
            'drizzle': '🌦 Морось',
            'light-rain': '🌦 Небольшой дождь',
            'rain': '🌧 Дождь',
            'moderate-rain': '🌧 Умеренный дождь',
            'heavy-rain': '⛈ Сильный дождь',
            'showers': '⛈ Ливень',
            'wet-snow': '🌧❄️ Дождь со снегом',
            'light-snow': '🌨 Небольшой снег',
            'snow': '❄️ Снег',
            'snow-showers': '❄️ Снегопад',
            'hail': '🌨 Град',
            'thunderstorm': '⛈ Гроза',
            'thunderstorm-with-rain': '⛈ Гроза с дождем',
            'thunderstorm-with-hail': '⛈ Гроза с градом'
        }
        
        condition_text = condition_translations.get(condition, condition)
        
        # Формируем сообщение
        message = f"""
🌆 **Погода в Челябинске**

📊 **Сейчас:**
🌡 Температура: {temp}°C (ощущается как {feels_like}°C)
{condition_text}
💨 Ветер: {wind_speed} м/с
📊 Давление: {pressure} мм рт.ст.
💧 Влажность: {humidity}%

👕 **Рекомендации по одежде** ({temp_category}):

**Основная одежда:**
""" + "\n".join([f"• {item}" for item in clothing])
        
        if additional:
            message += "\n\n**Дополнительно:**\n" + "\n".join([f"• {item}" for item in additional])
        
        message += f"\n\n🕐 Обновлено: {datetime.now().strftime('%H:%M:%S')}"
        
        return message
        
    except KeyError as e:
        logger.error(f"Key error in weather data: {e}")
        logger.error(f"Available keys: {list(weather_data.keys()) if weather_data else 'No data'}")
        return "❌ Ошибка в данных о погоде. Попробуйте позже."

# Обработчик команды /weather
@bot.message_handler(commands=['weather'])
def send_weather(message):
    try:
        # Отправляем сообщение о загрузке
        loading_msg = bot.send_message(message.chat.id, "⏳ Запрашиваю актуальные данные о погоде...")
        
        # Получаем данные о погоде
        weather_data = weather_service.get_weather(Config.CHELYABINSK_LAT, Config.CHELYABINSK_LON)
        
        # Форматируем сообщение
        weather_message = format_weather_message(weather_data)
        
        # Удаляем сообщение о загрузке и отправляем результат
        bot.delete_message(message.chat.id, loading_msg.message_id)
        bot.send_message(message.chat.id, weather_message, parse_mode=Config.PARSE_MODE)
        
    except Exception as e:
        logger.error(f"Error in send_weather: {e}")
        bot.send_message(message.chat.id, "❌ Произошла ошибка при получении погоды. Попробуйте позже.")

# Обработчик команды /start
@bot.message_handler(commands=['start'])
def send_welcome(message):
    welcome_text = """
🌤 **Погодный бот Челябинска**

Привет! Я помогу вам узнать текущую погоду в Челябинске и подскажу, как лучше одеться.

📋 **Доступные команды:**
/weather - Текущая погода с рекомендациями
/now - Краткий прогноз
/clothing - Только рекомендации по одежде
/help - Помощь

Просто напишите мне или используйте кнопки меню!
    """
    
    # Создаем меню
    markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
    btn1 = types.KeyboardButton('🌤 Погода сейчас')
    btn2 = types.KeyboardButton('👕 Как одеться?')
    btn3 = types.KeyboardButton('ℹ️ Помощь')
    markup.add(btn1, btn2, btn3)
    
    bot.send_message(
        message.chat.id,
        welcome_text,
        reply_markup=markup,
        parse_mode=Config.PARSE_MODE
    )

# Обработчик команды /now
@bot.message_handler(commands=['now'])
def send_now(message):
    try:
        weather_data = weather_service.get_weather(Config.CHELYABINSK_LAT, Config.CHELYABINSK_LON)
        
        if weather_data:
            fact = weather_data['fact']
            condition_translations = {
                'clear': '☀️', 'partly-cloudy': '⛅️', 'cloudy': '☁️',
                'overcast': '🌫', 'rain': '🌧', 'snow': '❄️'
            }
            
            condition_icon = condition_translations.get(fact['condition'], '🌤')
            
            short_message = f"""
{condition_icon} **Сейчас в Челябинске:**
🌡 {fact['temp']}°C (ощущается как {fact['feels_like']}°C)
💨 Ветер: {fact['wind_speed']} м/с
💧 Влажность: {fact['humidity']}%
            """
            bot.send_message(message.chat.id, short_message, parse_mode=Config.PARSE_MODE)
        else:
            bot.send_message(message.chat.id, "❌ Не удалось получить данные о погоде")
    except Exception as e:
        logger.error(f"Error in send_now: {e}")
        bot.send_message(message.chat.id, "❌ Ошибка при получении данных")

# Обработчик команды /clothing
@bot.message_handler(commands=['clothing'])
def send_clothing(message):
    try:
        weather_data = weather_service.get_weather(Config.CHELYABINSK_LAT, Config.CHELYABINSK_LON)
        
        if weather_data:
            fact = weather_data['fact']
            
            clothing, additional, temp_category = weather_service.get_clothing_recommendations(
                fact['temp'], fact['condition'], fact['wind_speed'], fact['feels_like']
            )
            
            clothing_message = f"""
👕 **Рекомендации по одежде для Челябинска**

Температура: {fact['temp']}°C (ощущается как {fact['feels_like']}°C)
Погода: {temp_category}

**Основная одежда:**
""" + "\n".join([f"• {item}" for item in clothing])
            
            if additional:
                clothing_message += "\n\n**Дополнительно:**\n" + "\n".join([f"• {item}" for item in additional])
            
            bot.send_message(message.chat.id, clothing_message, parse_mode=Config.PARSE_MODE)
        else:
            bot.send_message(message.chat.id, "❌ Не удалось получить данные для рекомендаций")
    except Exception as e:
        logger.error(f"Error in send_clothing: {e}")
        bot.send_message(message.chat.id, "❌ Ошибка при получении рекомендаций")

# Обработчик команды /help
@bot.message_handler(commands=['help'])
def send_help(message):
    help_text = """
🤖 **Погодный бот Челябинска - Помощь**

📋 **Команды:**
/weather - Полная информация о погоде с рекомендациями
/now - Краткая информация о текущей погоде
/clothing - Только рекомендации по одежде
/help - Эта справка

💡 **Как пользоваться:**
- Используйте кнопки меню для быстрого доступа
- Или вводите команды вручную
- Бот автоматически определяет лучшую одежду для текущей погоды

🌐 **Источник данных:** Яндекс.Погода
📍 **Город:** Челябинск
    """
    bot.send_message(message.chat.id, help_text, parse_mode=Config.PARSE_MODE)

# Обработчик текстовых сообщений
@bot.message_handler(content_types=['text'])
def handle_text(message):
    text = message.text.lower()
    
    if text in ['погода', 'погода сейчас', '🌤 погода сейчас']:
        send_weather(message)
    elif text in ['как одеться', 'одежда', '👕 как одеться?']:
        send_clothing(message)
    elif text in ['помощь', 'ℹ️ помощь']:
        send_help(message)
    else:
        bot.send_message(
            message.chat.id,
            "🤔 Не понял ваше сообщение. Используйте /help для списка команд или кнопки меню."
        )

# Админская команда для проверки статуса
@bot.message_handler(commands=['status'])
def send_status(message):
    if message.from_user.id not in Config.ADMIN_IDS:
        bot.send_message(message.chat.id, "❌ У вас нет доступа к этой команде")
        return
    
    # Тестовый запрос к API
    test_data = weather_service.get_weather(Config.CHELYABINSK_LAT, Config.CHELYABINSK_LON)
    api_status = "✅ Работает" if test_data else "❌ Не работает"
    
    status_text = f"""
🔧 **Статус бота**

🤖 Бот: {'✅ Активен' if bot.get_me() else '❌ Неактивен'}
🌤 API погоды: {api_status}
📍 Город: Челябинск ({Config.CHELYABINSK_LAT}, {Config.CHELYABINSK_LON})

📊 Конфигурация:
- BOT_TOKEN: {'✅ Установлен' if Config.BOT_TOKEN != "YOUR_BOT_TOKEN_HERE" else '❌ Не установлен'}
- API_KEY: {'✅ Установлен' if Config.YANDEX_WEATHER_API_KEY != "YOUR_YANDEX_WEATHER_API_KEY_HERE" else '❌ Не установлен'}
    """
    bot.send_message(message.chat.id, status_text, parse_mode=Config.PARSE_MODE)

# Запуск бота
if __name__ == "__main__":
    logger.info("🌤 Бот погоды запускается...")
    
    # Проверка конфигурации
    if Config.BOT_TOKEN == "YOUR_BOT_TOKEN_HERE":
        logger.error("❌ BOT_TOKEN не установлен!")
        exit(1)
    
    if Config.YANDEX_WEATHER_API_KEY == "YOUR_YANDEX_WEATHER_API_KEY_HERE":
        logger.error("❌ YANDEX_WEATHER_API_KEY не установлен!")
        exit(1)
    
    try:
        logger.info("✅ Конфигурация проверена успешно")
        logger.info("✅ Бот успешно запущен")
        bot.infinity_polling(timeout=60, long_polling_timeout=30)
        
    except Exception as e:
        logger.error(f"❌ Ошибка при работе бота: {e}")