import yt_dlp
import datetime
from typing import List, Dict, Any

def get_days_since_upload(upload_date_str: str) -> int:
    """Calculates days since upload from YYYYMMDD string."""
    if not upload_date_str:
        return 365 # Наказание, если нет даты
    try:
        dt = datetime.datetime.strptime(upload_date_str, "%Y%m%d")
        delta = datetime.datetime.now() - dt
        days = delta.days
        return days if days > 0 else 1
    except:
        return 365

def fetch_top_videos(query: str, fast_limit: int = 100, final_limit: int = 30) -> List[str]:
    """Тот самый двухэтапный сбор данных.
    1. Быстрый поиск 100 элементов чтобы отсеять откровенно слабые.
    2. Глубокий парсинг лучших 50 чтобы выбрать топ-30.
    """
    print(f"[*] Этап 1: Быстрый поиск топ-{fast_limit} видео по запросу '{query}'...")
    
    ydl_fast_opts = {
        'extract_flat': True,
        'quiet': True,
        'no_warnings': True,
        'simulate': True,
    }
    
    fast_results = []
    with yt_dlp.YoutubeDL(ydl_fast_opts) as ydl:
        try:
            # Парсим 100 видео с помощью экстрактора ytsearch
            res = ydl.extract_info(f"ytsearch{fast_limit}:{query}", download=False)
            if 'entries' in res:
                fast_results = list(res['entries'])
        except Exception as e:
            print(f"[!] Ошибка при поиске: {e}")
            return []

    # Предварительная фильтрация
    candidates = []
    for entry in fast_results:
        # Пропускаем, если слишком короткое (шортсы)
        duration = entry.get('duration')
        if duration is not None and duration < 120:
            continue
            
        view_count = entry.get('view_count') or 0
        video_id = entry.get('id')
        if not video_id:
            continue

        # Берем только более-менее популярные предварительно, если просмотров почти нет - в топку
        if view_count < 1000:
            continue

        candidates.append({
            'id': video_id,
            'url': f"https://www.youtube.com/watch?v={video_id}",
            'views': view_count,
            'title': entry.get('title')
        })

    # Сортируем просто по просмотрам и оставляем топ 50 для детального анализа
    candidates.sort(key=lambda x: x['views'], reverse=True)
    candidates = candidates[:50]
    print(f"[*] Найдено {len(candidates)} кандидатов для глубокого анализа.")

    print(f"[*] Этап 2: Глубокий парсинг кандидатов...")
    ydl_deep_opts = {
        'quiet': True,
        'no_warnings': True,
        'simulate': True,
        'sleep_interval': 2,    # Пауза минимум 2 секунды между запросами
        'max_sleep_interval': 5, # Максимум 5 секунд (рандомизация защищает от детекции ботов)
    }

    final_videos = []
    with yt_dlp.YoutubeDL(ydl_deep_opts) as ydl:
        for idx, cand in enumerate(candidates, 1):
            url = cand['url']
            try:
                print(f"    - Анализируем {idx}/{len(candidates)}: {cand['title'][:30]}...")
                info = ydl.extract_info(url, download=False)
                
                views = info.get('view_count') or 1
                likes = info.get('like_count') or 0
                comments = info.get('comment_count') or 0
                upload_date = info.get('upload_date')

                days = get_days_since_upload(upload_date)
                
                # Cкоринг
                # a. Охват относительно возраста
                reach_score = views / days
                # b. Вовлеченность = (Лайки + Комменты*5) / Просмотры
                engagement_rate = (likes + (comments * 5)) / views
                
                final_score = (reach_score * 0.4) + (engagement_rate * 1000000 * 0.6)
                
                final_videos.append({
                    'url': url,
                    'title': info.get('title'),
                    'score': final_score,
                    'views': views,
                    'likes': likes,
                    'comments': comments
                })
            except Exception as e:
                print(f"    [!] Ошибка при обработке {url}: {e}")

    # Итоговый рейтинг и обрезка до нужного лимита
    final_videos.sort(key=lambda x: x['score'], reverse=True)
    top_urls = [v['url'] for v in final_videos[:final_limit]]
    
    print(f"[*] Собрано {len(top_urls)} отборных видео.")
    return top_urls
