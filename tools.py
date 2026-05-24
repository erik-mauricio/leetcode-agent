TOOLS = [
    {
        "name": "add_problem",
        "description": "Add a new LeetCode problem to the tracker after the user solves or attempts it.",
        "input_schema": {
            "type": "object",
            "properties": {
                "title": {"type": "string", "description": "Problem title, e.g. 'Two Sum'"},
                "number": {"type": "number", "description": "LeetCode problem number"},
                "difficulty": {
                    "type": "string",
                    "enum": ["Easy", "Medium", "Hard"],
                },
                "topics": {
                    "type": "array",
                    "items": {"type": "string"},
                    "description": "Topics, e.g. ['Array', 'Hash Map']",
                },
                "solved": {"type": "boolean"},
                "time_taken_minutes": {"type": "number"},
                "notes": {"type": "string"},
            },
            "required": ["title", "difficulty", "topics", "solved"],
        },
    },
    {
        "name": "list_problems",
        "description": "List tracked problems, optionally filtered by topic, difficulty, or solved status.",
        "input_schema": {
            "type": "object",
            "properties": {
                "difficulty": {"type": "string", "enum": ["Easy", "Medium", "Hard"]},
                "topic": {"type": "string"},
                "solved": {"type": "boolean"},
            },
        },
    },
    {
        "name": "analyze_weak_topics",
        "description": "Analyze the user's performance to find weak topics (low solve rate).",
        "input_schema": {"type": "object", "properties": {}},
    },
    {
        "name": "recommend_next",
        "description": "Recommend the next problem(s) to practice based on weak topics.",
        "input_schema": {
            "type": "object",
            "properties": {
                "count": {"type": "number", "description": "How many to recommend (default 3)"},
            },
        },
    },
    {
        "name": "update_problem",
        "description": "Update an existing problem entry (mark solved, add notes, etc.).",
        "input_schema": {
            "type": "object",
            "properties": {
                "title": {"type": "string"},
                "updates": {
                    "type": "object",
                    "description": "Fields to update (solved, notes, time_taken_minutes, etc.)",
                },
            },
            "required": ["title", "updates"],
        },
    },
    {
        "name": "get_stats",
        "description": "Return total solved, solve rate by difficulty, and other stats.",
        "input_schema": {"type": "object", "properties": {}},
    },
]