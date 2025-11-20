# Конфигурационные настройки бота
import os

class Config:
    # Токен бота от @BotFather
    BOT_TOKEN = "8462974808:AAHunUPUqhIZWCrzmc6MlXF5eEx3vjtuH38"
    
    # API ключ Яндекс.Погоды (получить на https://yandex.ru/dev/weather/)
    WEATHER_API_KEY = '82871acdfea87fa363731c0fb5fe4570'
    
    # Координаты Челябинска
    CHELYABINSK_LAT = 55.1644
    CHELYABINSK_LON = 61.4368
    
    # Настройки API
    WEATHER_API_URL = "https://api.weather.yandex.ru/v2/forecast?lat=52.37125&lon=4.89388"
    WEATHER_API_TIMEOUT = 10
    
    # Настройки бота
    PARSE_MODE = "Markdown"
    
    # Список администраторов (замените на свои ID)
    ADMIN_IDS = [979062159]
    
    # Настройки логирования
    LOG_LEVEL = "INFO"