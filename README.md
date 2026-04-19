# YouTube to NotebookLM Autonomous Agent 🚀

This repository contains a fully autonomous AI research agent that scrapes YouTube for a specific topic, analyzes engagement metrics dynamically, and uses Google's NotebookLM to synthesize the final analysis into comprehensive articles, study guides, and audio podcasts.

## Features

- **Automated YouTube Extraction**: Uses `yt-dlp` to gather top videos related to the topic.
- **Smart Two-Stage Scoring**: 
  1. Broad filtering to reject Shorts and low-view content.
  2. Deep extraction to calculate a weighted score based on **Reach** (views over time) and **Engagement** (comments and likes vs views).
- **NotebookLM Integration**: Connects via the UNOFFICIAL `notebooklm-py` API to bypass limits.
- **Agentic Generation (Chain-of-Prompts)**: Instructs the NotebookLM LLM (Gemini 2.5) to write a comprehensive long-read Markdown article automatically split by sections.
- **Audio Overviews**: Generates professional podcasts (in Dual Languages: English and Russian) directly within NotebookLM.
- **Cloud-Only Architecture**: Zero cluttered local disk space. All articles, flashcards, and audio podcasts are delivered straight to your cloud NotebookLM account as Notes and Artifacts.

## Installation

1. Clone the repository
```bash
git clone https://github.com/ReshadVerse/youtube_research.git
cd youtube_research
```

2. Setup virtual environment
```bash
python -m venv .venv
# On Windows
.venv\Scripts\activate
# On Linux/MacOS
source .venv/bin/activate
```

3. Install dependencies
```bash
pip install -r requirements.txt
playwright install chromium
```

## Usage

First, you must authenticate your Google Account via the CLI to generate `storage_state.json`:
```bash
notebooklm login
```

Then, run the agent with any research topic you like:
```bash
python main.py "Latest features in AI Agent Frameworks 2026"
```

Wait 10-15 minutes, check your [NotebookLM Dashboard](https://notebooklm.google.com/), and enjoy your new automated Audio Podcasts and fully researched notes!

---
*Built with Antigravity.*
