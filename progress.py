#Progress Tracking Bar

import json
import time 
from datetime import datetime
from getpass import getpass
from urllib.error import HTTPError
from urllib.parse import quote 
from urllib.request import Request,urlopen

PROJECT = "Sign-tifically-speaking"
GOAL_HOURS = 100
REFRESH_SECONDS = 60

def duration(seconds):
    hours, rest = divmod(int(seconds),3600)
    minutes, seconds = divmod(rest,(60))
    return f"{hours}h {minutes:02}m {seconds:02}"

def progess(seconds):
    goal = GOAL_HOURS* 3600
    fraction = min(seconds / goal, 1)
    filled = int(fraction * 30)
    bar = "#" *filled + "-" * (30-filled)
    remaining = "Goal reached" if seconds >= goal else duration (goal-seconds) + "left"
    return f"[{bar}] {fraction:.2%} | {duration(seconds)} | {remaining}"

def fetch(user,project,key):
    path = f"{quote(user,safe='')}/project/{quote(project,safe='')}"
    request = Request("https://hackatime.hackclub.com/api/v1/users/" + path)
    if key:
        request.add_header("Authorization","Bearer" + key)
    with urlopen(request,timeout=12) as response:
        return max(0, (int(json.load(response)["total_seconds"])))

def main():
    user = input("Hacktime username or user ID:").strip()
    if not user:
        return 
    project = input(f"Project name [Enter for {PROJECT}]:").strip() or PROJECT
    key = ""
    print(f"{project} | {GOAL_HOURS}h goal | Refresh every {REFRESH_SECONDS}s | Ctrl+C to stop")
    while True:
        try:
            seconds = fetch(user, project, key)
            print(datetime.now().strftime("%H:%M:%S"), progess(seconds), flush=True)
        except HTTPError as error:
            if error.code in (401,403) and not key :
                key = ("Access restricted. Hackatime API key (hidden, Enter to quit): ").strip()
                if not key:
                    return
                continue
            if error.code == 404 :
                print("No data found. Check your Hacktime ID and excat project name on the dashboard")
                return
            if error.code in (401, 403):
                print("Access denied. Check your Hackatime API key and user ID.")
                return
            if error.code == 429:
                print("Rate limited. Waiting five minutes.")
                time.sleep(300)
                continue
            print(f"HTTP {error.code}. Retrying next refresh.")
        except (OSError, KeyError, TypeError, ValueError):
            print("Could not read Hackatime data. Retrying next refresh.")
        time.sleep(REFRESH_SECONDS)

if __name__ == "__main__":
    try:
        main()
    except (KeyboardInterrupt, EOFError):
        print("\nTracker closed.")         