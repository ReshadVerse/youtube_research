import asyncio
import os
import json
import re
from notebooklm import NotebookLMClient
from prompts import STRUCTURE_GENERATION_PROMPT, SECTION_GENERATION_PROMPT_TEMPLATE

async def create_notebook_with_sources(client: NotebookLMClient, topic: str, urls: list[str]) -> str:
    print(f"[*] Создаем новый блокнот для темы: '{topic}'...")
    nb = await client.notebooks.create(f"YT Research: {topic}")
    notebook_id = nb.id
    
    print(f"[*] Блокнот создан (ID: {notebook_id}). Начинаем загрузку {len(urls)} источников...")
    success_count = 0
    for idx, url in enumerate(urls, 1):
        print(f"    - Добавляем источник {idx}/{len(urls)}: {url}")
        try:
            # Устанавливаем wait=True чтобы NLM успел обработать каждый линк
            await client.sources.add_url(notebook_id, url, wait=True)
            success_count += 1
            # Небольшая пауза чтобы не триггерить rate limits Google
            await asyncio.sleep(2)
        except Exception as e:
            print(f"    [!] Ошибка добавления {url}: {e} - игнорируем.")
    
    print(f"[*] Завершено. Успешно загружено источников: {success_count}/{len(urls)}")
    return notebook_id

async def generate_long_article(client: NotebookLMClient, notebook_id: str):
    print(f"[*] Генерируем структуру статьи...")
    toc_res = await client.chat.ask(notebook_id, STRUCTURE_GENERATION_PROMPT)
    toc_text = toc_res.answer

    # Пытаемся вытянуть JSON из ответа
    sections = []
    try:
        match = re.search(r'\[.*\]', toc_text, re.DOTALL)
        if match:
            json_str = match.group(0)
            sections = json.loads(json_str)
        else:
            raise ValueError("No JSON block found")
    except Exception as e:
        print(f"[!] Не удалось распарсить JSON оглавления: {e}")
        # Фолбэк на простые строки, если JSON сломался
        sections = [line.strip("- *") for line in toc_text.split('\n') if line.strip()][:5]

    print(f"[*] Получено {len(sections)} секций. Начинаем глубокую генерацию...")
    
    full_article = f"# Подробный анализ по материалам\n\n"
    
    for idx, section in enumerate(sections, 1):
        print(f"    - Пишем секцию {idx}/{len(sections)}: {section}")
        prompt = SECTION_GENERATION_PROMPT_TEMPLATE.format(section_name=section)
        
        try:
             res = await client.chat.ask(notebook_id, prompt)
             full_article += f"## {section}\n\n{res.answer}\n\n"
             await asyncio.sleep(3)
        except Exception as e:
             print(f"    [!] Ошибка генерации секции: {e}")
             full_article += f"## {section}\n\n*Ошибка при генерации контента для этой секции.*\n\n"

    # Добавляем статью обратно в NotebookLM как заметку (добавочный шаг)
    try:
        print(f"[*] Пытаемся закрепить статью как 'Заметку' в самом NotebookLM...")
        await client.notes.create(notebook_id, "Итоговая Аналитическая Статья", full_article)
        print("[*] Статья успешно сгенерирована и закреплена в вашем блокноте NotebookLM!")
    except Exception as e:
        print(f"[!] Не удалось закрепить заметку в NotebookLM: {e}")

async def generate_study_materials(client: NotebookLMClient, notebook_id: str):
    print(f"[*] Генерируем обучающие флэш-карточки (Study Guide)...")
    try:
        status = await client.artifacts.generate_flashcards(notebook_id)
        await client.artifacts.wait_for_completion(notebook_id, status.task_id)
        print(f"[*] Флэш-карточки успешно добавлены в NotebookLM")
    except Exception as e:
        print(f"[!] Ошибка создания флэш-карточек: {e}")

async def generate_podcast(client: NotebookLMClient, notebook_id: str, lang_instructions: str):
    print(f"[*] Ставим в очередь генерацию Audio Overview (подкаста)... Она может занять 5-15 минут.")
    try:
        status = await client.artifacts.generate_audio(notebook_id, instructions=lang_instructions)
        
        # Ждем завершения на стороне сервера, чтобы убедиться, что он готов
        await client.artifacts.wait_for_completion(notebook_id, status.task_id)
        print(f"[*] Подкаст сгенерирован и доступен в NotebookLM!")
    except Exception as e:
        print(f"[!] Ошибка создания подкаста: {e}")
