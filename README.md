# Movie Assistant

An AI agent that helps you find the perfect movie or series to watch. Built with tool-first architecture, persistent memory, and multi-turn reasoning — implemented across 4 stacks to demonstrate polyglot agent engineering.

> **Status**: Implemented | 4 variants | Production-ready patterns

---

## What It Does

- **Smart search** — finds movies by genre, title, or mood ("I want something funny from the 90s")
- **Feeling-based recommendation** — infers genre from emotional cues ("I'm sad" → drama/feel-good)
- **Multi-criteria filtering** — combines genre, decade, runtime, rating in natural language
- **Surprise mode** — random pick when you can't decide
- **Persistent watchlist** — save, remove, and list movies to watch later
- **Disliked genres memory** — remembers preferences like "I don't like horror"
- **Auto-refreshing catalog** — fetches fresh data when the local list is older than 24h

---

## Architecture

### Tool-First Design

| Tool | Purpose |
|------|---------|
| `is_list_updated` | Checks if the media catalog was refreshed in the last 24h |
| `get_media_list` | Reads the local cached catalog |
| `download_media_list` | Fetches the latest catalog from remote source |
| `manage_watchlist` | Adds, removes, or lists saved titles (with deduplication) |

### Memory & State

- **media.json** — cached catalog of movies/series
- **watchlist.json** — persistent user watchlist
- **last_update.txt** — timestamp for cache invalidation
- **disliked genres** — stored in conversation context for filtering

---

## Variants

| Variant | Framework | Language | Location |
|---------|-----------|----------|----------|
| Google ADK | Google Agent Development Kit | TypeScript | `ts-google-adk/` |
| Google ADK | Google Agent Development Kit | Python | `python-google-adk/` |
| LangGraph | LangGraph (LangChain) | TypeScript | `ts-langgraph/` |
| LangGraph | LangGraph (LangChain) | Python | `python-langgraph/` |

All variants share the same tool set and prompt engineering, adapted to each framework's patterns.

---

## Quick Start

### TypeScript — Google ADK

```bash
cd ts-google-adk
npm install
# Add your model API key to environment
npx tsx agent.ts
```

### Python — Google ADK

```bash
cd python-google-adk
pip install -r requirements.txt  # or use uv
python -m movie_assistant.agent
```

### TypeScript — LangGraph

```bash
cd ts-langgraph
npm install
# Configure .env with LANGSMITH_API_KEY (optional, for tracing)
npm run dev
```

### Python — LangGraph

```bash
cd python-langgraph/media-assistant
pip install -e ".[dev]"
# Configure .env
langgraph dev
```

---

## Tech Stack

| Layer | Technology |
|-------|-----------|
| Frameworks | Google ADK, LangGraph, LangChain |
| Languages | TypeScript, Python |
| Validation | Zod (TypeScript schemas for tool parameters) |
| Testing | Jest (TS), pytest + LangSmith (Py) |
| Observability | LangSmith integration ready (`@pytest.mark.langsmith`) |
| IDE | LangGraph Studio compatible |

---

## Example Interaction

```
User: I want a comedy from the 90s under 2 hours
Agent: Here are 3 matches...
      1. Groundhog Day (1993) — 101 min
      2. Mrs. Doubtfire (1993) — 125 min
      3. Ace Ventura (1994) — 86 min

User: save Ace Ventura
Agent: "Ace Ventura" added to your watchlist.

User: I don't like horror
Agent: Noted. I'll exclude horror from future suggestions.

User: surprise me
Agent: Pulp Fiction (1994) — 154 min, Crime/Drama
```

---

## Key Patterns Demonstrated

1. **Tool-first agent design** — agent reasoning is driven by structured tool calls, not free-form generation
2. **Schema validation with Zod** — dynamic parameters (`add|remove|list`) validated at runtime
3. **Temporal cache invalidation** — 24h TTL prevents stale data without unnecessary API calls
4. **Multi-turn stateful conversation** — watchlist and preferences persist across the session
5. **Polyglot parity** — same agent logic in TS and Python, Google ADK and LangGraph
6. **Observability-ready** — LangSmith tracing hooks for production debugging

---

## Screenshots

<div align="center">
  <img src="python-langgraph/media-assistant/static/studio_ui.png" alt="LangGraph Studio view" width="75%" />
  <p><em>Agent graph visualized in LangGraph Studio</em></p>
</div>

---

## Project Structure

```
movie-assistant/
├── ts-google-adk/          # TypeScript + Google ADK
│   ├── agent.ts
│   └── package.json
├── python-google-adk/      # Python + Google ADK
│   └── movie_assistant/
│       └── agent.py
├── ts-langgraph/           # TypeScript + LangGraph
│   ├── src/
│   │   ├── agent.ts
│   │   ├── tools.ts
│   │   └── prompts.ts
│   ├── tests/
│   └── package.json
├── python-langgraph/       # Python + LangGraph
│   └── media-assistant/
│       ├── src/agent/graph.py
│       ├── tests/
│       └── pyproject.toml
├── spec                    # System prompt specification
└── README.md               # This file
```

---

## Why This Exists

This project demonstrates agent engineering patterns requested in AI Agent Engineer roles:

- **Tool calling** with validated schemas
- **Memory and persistence** beyond the chat session
- **Multi-turn reasoning** with structured outputs
- **Cross-framework fluency** (Google ADK + LangGraph)
- **Polyglot delivery** (TypeScript + Python)
- **Production observability** (LangSmith, Studio)

---

## License

MIT
