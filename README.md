# Article Maker

A multi-agent [crewAI](https://crewai.com) pipeline that turns a topic into a ready-to-render **TikTok carousel** (in Bahasa Indonesia with light English mixed in, aimed at Indonesian viewers aged 18–34), exposed through a small Flask API.

You send a topic, the API starts the crew in the background, and you poll for the finished carousel as structured JSON.

## How it works

Four agents run sequentially (`Process.sequential`), each handing its output to the next:

| # | Agent | Task | What it does |
|---|-------|------|--------------|
| 1 | Content Research Specialist | `research_task` | Searches the web (via [Serper](https://serper.dev)) for 3–8 credible references and key insights on the topic |
| 2 | Content Strategy Architect | `content_strategy_task` | Plans the slide-by-slide structure and picks a mix of slide templates |
| 3 | Bilingual Content Creator | `content_writing_task` | Writes the slide copy following each template's format and character limits |
| 4 | Quality Control | `quality_control_task` | Validates content and template IDs, and emits the final JSON |

The final task is validated against a Pydantic schema (`TikTokCarousel` in `src/article_maker/crew.py`), so the output is JSON rather than free text:

```json
{
  "data": [
    {
      "order": 1,
      "brand_template_id": "EAGq4qmELk8",
      "data": {
        "page_number": { "type": "text", "text": "01" },
        "main_title": { "type": "text", "text": "..." },
        "brief_title": { "type": "text", "text": "..." }
      }
    }
  ]
}
```

There are 12 slide templates (title, short/long explanation, numbered and unordered lists, step-by-step, reference, attribution, closing). Their IDs and field specs live in `src/article_maker/config/tasks.yaml`.

## Project layout

```
src/article_maker/
├── main.py              # Flask API + background task runner
├── crew.py              # Agents, tasks, crew and the output schema
├── config/
│   ├── agents.yaml      # Agent roles, goals and backstories
│   └── tasks.yaml       # Task prompts and template definitions
└── tools/custom_tool.py # Placeholder for custom tools (unused)
knowledge/               # Template leftover (user_preference.txt); not wired into the crew
```

## Setup

Requires Python >=3.10, <3.14 and [uv](https://docs.astral.sh/uv/).

```bash
pip install uv
uv sync
```

Create a `.env` file in the project root:

```bash
OPENAI_API_KEY=...   # LLM used by the agents (crewAI default)
SERPER_API_KEY=...   # web search used by the research agent
```

`requirements.txt` and `requirements-win.txt` are also provided for plain `pip` installs on Linux/macOS and Windows respectively.

## Running the API

```bash
uv run python -m article_maker.main
```

The server listens on `http://0.0.0.0:5000` (Flask debug mode is on).

### Endpoints

| Method | Path | Description |
|--------|------|-------------|
| `POST` | `/run` | Start a job. Body: `{"topic": "..."}`. Returns `202` with a `task_id` |
| `GET` | `/status/<task_id>` | Job status. When `completed`, includes `data` (the slides) and `total_slides` |
| `GET` | `/tasks` | List all jobs (debugging) |
| `DELETE` | `/tasks/<task_id>` | Remove a job from memory |

A job's `status` moves through `pending` → `running` → `completed` or `failed`. A failed job returns an `error` and `debug_info` containing the raw model output.

### Example

```bash
# start a job
curl -X POST http://localhost:5000/run \
  -H "Content-Type: application/json" \
  -d '{"topic": "How to build a morning routine"}'
# => {"success": true, "task_id": "<id>", "status": "pending", ...}

# poll until status is "completed"
curl http://localhost:5000/status/<id>
```

## Customizing

- **Agents:** edit `src/article_maker/config/agents.yaml`
- **Tasks, prompts and slide templates:** edit `src/article_maker/config/tasks.yaml`
- **Crew wiring, tools and output schema:** edit `src/article_maker/crew.py`
- **API behaviour:** edit `src/article_maker/main.py`

## Known limitations

- Job state is kept **in memory**: it is lost on restart and not shared across workers.
- The API has **no authentication** yet (see the TODO in `main.py`).
- Flask's built-in dev server is used; put the app behind a production WSGI server before exposing it.
- The `train`, `replay` and `test` scripts declared in `pyproject.toml` are crewAI template leftovers and are not implemented, and `crewai run` is not the way to start the app; use the command above.
