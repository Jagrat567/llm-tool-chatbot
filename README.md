# llm-tool-chatbot

A terminal chatbot built with the Gemini API that can use tools.

## Tools
- **get_weather**: weather for a city (sample data, not live)
- **calculate**: solves math
- **save_note**: saves a note to `notes.txt`

## Setup
1. `pip install -r requirements.txt`
2. Create a `.env` file with `GEMINI_API_KEY=your-key`
3. `python main.py`

Type `quit` to exit.