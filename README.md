# Telegram Native CRM Bot

A pragmatic, Telegram-first CRM spine. Forward messages, add lead lines, and export structured data.

## Features

- **Forward & Capture**: Forward messages from any chat to the bot.
- **Lead Parsing**: Deterministic parsing of "lead lines" (e.g., `Company / role: founder #tag`).
- **Structure**: Extracts company, handles, meeting context, role, tags, etc.
- **AI Enrichment** (Optional): Uses LLMs to extract more info from the message text.
- **Export**: CSV export via Telegram command `/export` or HTTP API.

## Setup

### Prerequisites

- Python 3.11+
- Docker (optional)

### Configuration

Create a `.env` file:

```bash
TELEGRAM_BOT_TOKEN=your_token_here
DATABASE_URL=sqlite:///./db.sqlite3
ENABLE_AI_ENRICHMENT=False
AI_PROVIDER=openai
AI_API_KEY=sk-...
```

### Local Development

1. **Install Dependencies**
   ```bash
   pip install poetry
   poetry install
   ```

2. **Run Migrations**
   ```bash
   poetry run alembic upgrade head
   ```

3. **Run the System**
   
   You can run the start script which launches both API and Bot:
   ```bash
   ./start.sh
   ```
   
   Or run them separately:
   ```bash
   # Terminal 1: API
   poetry run uvicorn app.api.main:app --reload
   
   # Terminal 2: Bot
   poetry run python -m app.telegram.bot
   ```

### Docker

```bash
docker-compose up --build -d
```

## Usage

1. **Start**: Send `/start` to the bot.
2. **Capture Lead**: 
   - Forward a message to the bot.
   - Bot replies asking for details.
   - Reply with a formatted line.

   **Format Example**:
   > Outerscope / @adithyak / met: Devconnect HK / role: founder #bd #hk

   **Parsing Rules**:
   - `/` separates segments.
   - `met:` prefix for meeting context.
   - `role:` prefix for relationship role.
   - `collab:` prefix for collaboration ideas.
   - `@username` handles are extracted.
   - `#tags` are extracted.

3. **Export**:
   - Send `/export` to get a CSV file.
   - Or visit `http://localhost:8000/export?owner_tg_user_id=YOUR_ID`.

## Project Structure

- `app/telegram`: Bot handlers and parsing logic.
- `app/services`: Core logic (Users, Leads, AI).
- `app/models.py`: SQLModel database schema.
- `app/api`: FastAPI routes.

