import time
from datetime import datetime
from db import read_db, write_db
from collections import defaultdict

db = read_db()


def executeTool(callBack, input):
    return callBack(input)



def addProblem(inp: dict) -> dict:
    """
    Adds a new LeetCode problem to the tracker

    Preconditions:
        - inp["title"]      (str)  Problem title. Must be present and non-empty.
        - inp["difficulty"] (str)  One of "Easy", "Medium", "Hard".
        - inp["topics"]     (list[str])  At least one topic string.
        - inp["solved"]     (bool) Whether the user solved the problem.
        - inp.get("number")              (int | None)  LeetCode problem number.
        - inp.get("time_taken_minutes")  (float | None) Minutes spent.
        - inp.get("notes", "")           (str)  Optional free-text notes.

    Returns:
        dict with keys:
            "success" (bool)   – False if a duplicate title already exists.
            "message" (str)    – Human-readable result or error description.
            "problem" (dict)   – The newly created record (only on success).
    """
    title = inp["title"].strip().lower()
    existing_problems = db["problems"]
    for problem in existing_problems:
        problem_title = problem["title"].strip().lower()
        if title == problem_title:
            return {"success": False, "message": f"'{inp['title']}' already exists. Use update_problem instead."}
    record = {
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
    db["problems"].append(record)
    write_db(db)
    return {"success": True, "message": f"'{inp['title']}' added.", "problem": record}


def listProblems(inp: dict) -> dict:
    """
    Returns tracked problems, optionally filtered

    Preconditions:
        - inp is a dict; all keys are optional.
        - inp.get("difficulty") (str | None)  "Easy", "Medium", or "Hard".
        - inp.get("topic")      (str | None)  Topic string; matched
          case-insensitively against each problem's topics list.
        - inp.get("solved")     (bool | None) Filter by solved status.

    Returns:
        dict with keys:
            "problems" (list[dict])  – Filtered list of problem records.
            "count"    (int)         – Number of matching problems.
    """
    results = db["problems"]
    if inp.get("difficulty"):
        results = [problem[inp.get("difficulty")] for problem in results]
    if inp.get("topic"):
        results = [problem[inp.get("topic")] for problem in results]
    if inp.get("solved"):
        results = [problem[inp.get("solved")] for problem in results]
    return {"count": len(results), "problems": results}




def analyzeWeakTopics(_dict) -> dict:
    """
    Identify topics where the user's solve rate is lowest.

    What it does:
        Groups all problems by topic, computes the solve rate
        (solved / total) per topic, and returns topics sorted
        ascending by solve rate so the weakest appear first.

    Preconditions:
        - db["problems"] exists (may be empty).

    Returns:
        dict with keys:
            "weak_topics" (list[dict])  – Each entry contains:
                "topic"      (str)   Topic name.
                "total"      (int)   Problems attempted in this topic.
                "solved"     (int)   Problems solved in this topic.
                "solve_rate" (float) solved / total, range [0.0, 1.0].
    """
    problems = db["problems"]
    if not problems:
        return {"Success": "False", "Message": "Problem database is empty"}
    topic_stats = defaultdict(lambda: {"solved": 0, "total": 0})
    for problem in problems:
        for topic in problem["topics"]:
            topic_stats[topic]["total"] += 1
            if problem["solved"]:
                topic_stats[topic]["solved"] += 1

    results = []
    for topic, stats in topic_stats.items():
        solve_rate = stats["solved"] / stats["total"]
        record = {
            "topic": topic,
            "total": stats["total"],
            "solved": stats["solved"],
            "solve_rate": solve_rate
        }
        results.append(record)
    results.sort(key=lambda rec: rec["solve_rate"])
    return {"weak_topics": results}
    





def recommendNext(inp: dict) -> dict:
    """
    Suggest unsolved problems from the user's weakest topics.

    What it does:
        Calls analyzeWeakTopics to rank topics, then selects up to `count`
        unsolved problems weighted toward the weakest topics, and returns
        them as recommendations.

    Preconditions:
        - inp is a dict; all keys are optional.
        - inp.get("count") (int | None)  Number of problems to recommend;
          defaults to 3 if absent or None. Must be a positive integer.
        - db["problems"] must contain at least one unsolved problem for a
          non-empty recommendation list to be returned.

    Returns:
        dict with keys:
            "recommendations" (list[dict])  – Up to `count` problem records.
            "message"         (str)         – Summary or "no problems found" notice.
    """
    weakAreas = analyzeWeakTopics()
    count = inp.get("count", 3)

    weak_topics = [entry["topic"] for entry in weakAreas["weak_topics"]]
    unsolved = [p for p in db["problems"] if not p["solved"]]

    if not unsolved:
        return {"recommendations": [], "message": "No unsolved problems found."}

    recommendations = []
    seen = set()
    for topic in weak_topics:
        for problem in unsolved:
            if problem["id"] not in seen and topic in problem["topics"]:
                recommendations.append(problem)
                seen.add(problem["id"])
            if len(recommendations) == count:
                break
        if len(recommendations) == count:
            break

    for problem in unsolved:
        if len(recommendations) == count:
            break
        if problem["id"] not in seen:
            recommendations.append(problem)
            seen.add(problem["id"])

    return {
        "recommendations": recommendations,
        "message": f"{len(recommendations)} problem(s) recommended."
    }


def updateProblem(inp: dict) -> dict:
    """
    Updates fields on an existing problem record.

    Preconditions:
        - inp["title"]   (str)   Title of the problem to update. Required.
        - inp["updates"] (dict)  One or more fields to overwrite. Required,
          must be non-empty. Valid keys: "solved", "notes",
          "time_taken_minutes", "difficulty", "topics", "number".
          Unknown keys are written through without validation.
        - A problem with the given title must already exist in db["problems"].

    Returns:
        dict with keys:
            "success" (bool)   – False if the problem title was not found.
            "message" (str)    – Human-readable result or error description.
            "problem" (dict)   – The updated record (only on success).
    """
    title = inp["title"].strip().lower()
    existing_problems = db["problems"]
    for problem in existing_problems:
        problem_title = problem["title"].strip().lower()
        if title == problem_title:
            problem.update(inp["updates"])
            write_db(db)
            return {"success": True, "message": f"'{inp['title']}' updated.", "problem": problem}

    return {"success": False, "message": f"'{inp['title']}' does not exists. Use addProblem instead."}




def getStats(_dict) -> dict:
    """
    Compute aggregate statistics over all tracked problems.

    What it does:
        Iterates db["problems"] and calculates:
          - total problems tracked and total solved.
          - overall solve rate.
          - per-difficulty breakdown (total / solved / solve_rate).
          - average time_taken_minutes across solved problems that have a value.

    Preconditions:
        - db["problems"] exists (may be empty; returns zeroed stats).
        - No input parameters are required or used.

    Returns:
        dict with keys:
            "total"              (int)    Total problems in the tracker.
            "total_solved"       (int)    Problems marked solved.
            "solve_rate"         (float)  total_solved / total, or 0.0 if total is 0.
            "by_difficulty"      (dict)   Keys "Easy", "Medium", "Hard"; each maps to
                                          {"total": int, "solved": int, "solve_rate": float}.
            "avg_time_minutes"   (float | None)  Mean time across solved problems,
                                                  or None if no timed entries exist.
    """
    existing_problems = db["problems"]

    total = len(existing_problems)
    if not total:
        empty = {"total": 0, "solved": 0, "solve_rate": 0.0}
        return {
            "total": 0,
            "total_solved": 0,
            "solve_rate": 0.0,
            "by_difficulty": {"Easy": empty.copy(), "Medium": empty.copy(), "Hard": empty.copy()},
            "avg_time_minutes": None,
        }

    by_difficulty = {
        "Easy":   {"total": 0, "solved": 0, "solve_rate": 0.0},
        "Medium": {"total": 0, "solved": 0, "solve_rate": 0.0},
        "Hard":   {"total": 0, "solved": 0, "solve_rate": 0.0},
    }
    total_solved = 0
    times = []

    for problem in existing_problems:
        diff = problem.get("difficulty")
     
        by_difficulty[diff]["total"] += 1
        if problem["solved"]:
            by_difficulty[diff]["solved"] += 1
        if problem["solved"]:
            total_solved += 1
            if problem.get("time_taken_minutes") is not None:
                times.append(problem["time_taken_minutes"])

    for stats in by_difficulty.values():
        if stats["total"]:
            stats["solve_rate"] = stats["solved"] / stats["total"]

    return {
        "total": total,
        "total_solved": total_solved,
        "solve_rate": total_solved / total,
        "by_difficulty": by_difficulty,
        "avg_time_minutes": sum(times) / len(times) if times else None,
    }
   