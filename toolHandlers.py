import time
from datetime import datetime
from db import read_db, write_db

db = read_db()


def addProlem(inp):
    title = inp.strip().lower()
    existing_problems = db["problems"]
    for problem in existing_problems:
        problem_title = problem["title"].strip().lower()
        if title == problem_title:
            return {"success": False, "message": f"'{inp['title']}' already exists. Use update_problem instead."}
    problem = {
        "id": int(time.time() * 1000),
        "title": inp["title"],
        "number": inp.get("number"),
        "difficulty": inp["difficulty"],
        "topics": inp["topics"],
        "solved": inp["solved"],
        "time_taken_minutes": inp.get("time_taken_minutes"),
        "notes": inp.get("notes", ""),
        "attempts": 1,
        "last_attempted": datetime.now().isoformat(),
    }
    db["problems"].append(problem)
    write_db(db)
        
def getStats():
    """
    Returns a users stats
    """


        
    