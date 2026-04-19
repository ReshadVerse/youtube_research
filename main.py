import asyncio
import os
import sys
import re
import datetime
from youtube_parser import fetch_top_videos
from nlm_analytics import create_notebook_with_sources, generate_long_article, generate_study_materials, generate_podcast
from notebooklm import NotebookLMClient

from prompts import AUDIO_INSTRUCTIONS_EN, AUDIO_INSTRUCTIONS_RU

async def main():
    if len(sys.argv) < 2:
        print("Использование: python main.py \"<Тема для ресёрча>\"")
        print("Пример: python main.py \"Latest updates in OpenAI models 2026\"")
        return
        
    topic = " ".join(sys.argv[1:])
    
    print(f"\n" + "="*50)
    print(f"[{topic}] - Облачный ресёрч запущен")
    print("="*50)
    print(f"\n[1/3] Поиск и скоринг видео на YouTube...")
    
    # 1. Поиск и сбор топ-30 через двухэтапную проверку
    urls = fetch_top_videos(topic, fast_limit=100, final_limit=30)
    
    if not urls:
        print("[!] Не удалось найти подходящие видео.")
        return
        
    print(f"\n[2/3] Подключение к NotebookLM и загрузка источников...")
    # Автоматически коннектится через cookies, сохраненные при логине
    try:
        client = await NotebookLMClient.from_storage()
        
        async with client:
            # 2. Создание блокнота
            nb_id = await create_notebook_with_sources(client, topic, urls)
            
            print(f"\n[3/3] Запуск генерации контента на серверах Google...")
            
            # 3. Аналитическая статья (Лонгрид)
            await generate_long_article(client, nb_id)
            
            # 4. Флэш-карточки (Study Guide)
            await generate_study_materials(client, nb_id)
            
            # 5. Аудиоподкаст (EN)
            print("[*] Генерация английского подкаста...")
            await generate_podcast(client, nb_id, AUDIO_INSTRUCTIONS_EN)

            # 6. Аудиоподкаст (RU)
            print("[*] Генерация русского подкаста...")
            await generate_podcast(client, nb_id, AUDIO_INSTRUCTIONS_RU)
            
            print(f"\n" + "="*50)
            print(f"ГОТОВО! Все материалы доступны в вашем аккаунте на notebooklm.google.com")
            print("="*50)
            
    except Exception as e:
        print(f"[CRITICAL ERROR] Сбой API NotebookLM: {e}")

if __name__ == "__main__":
    asyncio.run(main())
