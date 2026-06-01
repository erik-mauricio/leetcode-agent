# main.py
from dotenv import load_dotenv
load_dotenv()

from agent import run_agent

ACTIONS = [
    {"label": "Log a problem I just attempted",     "intent": "log_problem"},
    {"label": "What should I practice next?",       "intent": "recommend_next"},
    {"label": "Show my stats",                      "intent": "get_stats"},
    {"label": "List my problems",                   "intent": "list_problems"},
    {"label": "Update an existing problem",         "intent": "update_problem"},
    {"label": "Analyze my weak topics",             "intent": "analyze_weak_topics"},
]


def show_menu():
    print("\nWhat do you want to do?")
    for i, action in enumerate(ACTIONS, start=1):
        print(f"  {i}. {action['label']}")
    print("  0. Exit\n")


def get_detail(intent):
    """Ask a focused follow-up only when needed."""
    if intent == "log_problem":
        return input('Describe it (e.g. "Two Sum, Easy, Array/HashMap, solved, 15 mins"): ')
    if intent == "update_problem":
        return input("Which problem and what to update? ")
    if intent == "list_problems":
        return input("Any filter? (difficulty/topic/unsolved, or press Enter for all): ")
    return ""


def main():
    print("LeetCode Grinding Agent")
    print("─────────────────────────────────────────")

    history = []

    while True:
        show_menu()
        choice = input("Choose (0-6): ").strip()

        if choice == "0":
            print("Good luck grinding!")
            break

        if not choice.isdigit() or not (1 <= int(choice) <= len(ACTIONS)):
            print("Invalid choice — try again.")
            continue

        action = ACTIONS[int(choice) - 1]
        detail = get_detail(action["intent"])

        message = f"Action: {action['label']}"
        if detail:
            message += f"\nDetail: {detail}"

        try:
            result = run_agent(message, history)
            history = result["history"][-10:]
            print(f"\nAgent: {result['response']}\n")
        except Exception as e:
            print(f"Error: {e}")


if __name__ == "__main__":
    main()
