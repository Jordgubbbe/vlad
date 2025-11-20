try:
    import telebot
    print("✅ telebot установлен")
except ImportError:
    print("❌ telebot не установлен")

try:
    import requests
    print("✅ requests установлен")
except ImportError:
    print("❌ requests не установлен")

try:
    import json
    print("✅ json установлен")
except ImportError:
    print("❌ json не установлен")