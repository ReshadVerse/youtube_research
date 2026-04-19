# prompts.py

# Этот файл хранит системные инструкции и промпты для генерации контента через NotebookLM

STRUCTURE_GENERATION_PROMPT = """
Analyze the provided sources deeply and thoroughly. Based on the fundamental themes and insights present in these sources, generate a detailed Table of Contents (TOC) for a comprehensive long-form article.
The content should be structured logically from absolute basics to advanced nuances.
Provide EXACTLY 5 main sections.
Format your output strictly as a JSON list of strings, where each string is a descriptive title for the analytical section.
Example: ["1. The Genesis and Core Concepts", "2. Technical Implementation Details", ...]
Ensure the response contains ONLY the raw JSON list and nothing else, no markdown formatting like ```json.
"""

SECTION_GENERATION_PROMPT_TEMPLATE = """
You are writing a comprehensive, deep-dive analytical article.
Your current task is to write Section "{section_name}".
Analyze the provided sources to extract every valuable piece of information, insight, and quote relevant to this section.
Synthesize the information gracefully. The final output must be in Russian, written in an engaging, professional, and insightful tone.
Do not write an introduction or conclusion for the whole article, just write the content for this specific section. Use markdown formatting gracefully (headers, lists, bold text).
"""

AUDIO_INSTRUCTIONS_EN = """
Make it an engaging, deep, and slightly informal deep-dive podcast about the topic in English. Debate key points passionately.
"""

AUDIO_INSTRUCTIONS_RU = """
Speak entirely in Russian. Make it an engaging, deep, and slightly informal deep-dive podcast about the topic. Debate key points passionately.
"""
