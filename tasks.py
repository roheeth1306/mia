import datetime
import json
import os
import re
import subprocess
import threading
import time
import urllib.parse
import webbrowser

try:
    import winsound
except ImportError:  # not on Windows
    winsound = None

# ---------------------------------------------------------------------------
# Mia's skills. Each skill is one small function that looks at what you said
# and either does something safe and returns a short note for Mia, or returns None.
# To add a new skill: write a function like the ones below and add it to SKILLS
# at the bottom of this file.
#
# Nothing here can delete, move or change your files. Reminders and notes are
# only written to reminders.json and notes.json next to this file.
# ---------------------------------------------------------------------------

BASE = os.path.dirname(os.path.abspath(__file__))
REMINDER_FILE = os.path.join(BASE, "reminders.json")
NOTES_FILE = os.path.join(BASE, "notes.json")

SITES = {
    "youtube": "https://www.youtube.com",
    "google": "https://www.google.com",
    "gmail": "https://mail.google.com",
    "github": "https://github.com",
    "maps": "https://maps.google.com",
    "spotify": "https://open.spotify.com",
    "whatsapp": "https://web.whatsapp.com",
}
APPS = {
    "notepad": "notepad.exe",
    "calculator": "calc.exe",
}

POLITE = r"^(?:(?:hey|hi|ok|okay|so|mia|please|can you|could you|will you|would you|just)\s+)+"
TIME = r"(?P<h>\d{1,2})(?: (?P<mi>\d{2}))?(?: ?(?P<ap>a m|p m|am|pm))?"
UNITS = {"second": 1, "minute": 60, "hour": 3600}

_lock = threading.Lock()
_due = []  # reminders that are due and waiting for Mia to say them


def _normalize(text):
    t = text.lower().strip()
    t = re.sub(r"[^a-z0-9\s']", " ", t)
    t = re.sub(r"\s+", " ", t).strip()
    t = re.sub(POLITE, "", t)
    return re.sub(r"(?:\s+(?:please|for me|now|right now|today))+$", "", t)


def _load(path):
    if not os.path.exists(path):
        return []
    try:
        with open(path, "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return []


def _save(path, data):
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)


def _clock(dt):
    return dt.strftime("%I:%M %p").lstrip("0")


def _describe(dt):
    now = datetime.datetime.now()
    if dt.date() == now.date():
        return "today at " + _clock(dt)
    if dt.date() == now.date() + datetime.timedelta(days=1):
        return "tomorrow at " + _clock(dt)
    return dt.strftime("%A %d %B") + " at " + _clock(dt)


# ---------------------------------------------------------------------------
# Reminder timing
# ---------------------------------------------------------------------------

def _next_time(hour, minute, ampm, tomorrow):
    now = datetime.datetime.now()
    if minute > 59 or hour > 23:
        return None
    if ampm:
        pm = ampm.startswith("p")
        if hour < 1 or hour > 12:
            return None
        if hour == 12:
            hour = 12 if pm else 0
        elif pm:
            hour += 12
        hours = [hour]
    elif hour == 0 or hour >= 13:
        hours = [hour]
    else:
        # "at 6" could mean 6 am or 6 pm, so take whichever comes next
        hours = [hour % 12, hour % 12 + 12]
    day = now.date() + datetime.timedelta(days=1 if tomorrow else 0)
    options = [datetime.datetime.combine(day, datetime.time(h, minute)) for h in hours]
    future = [o for o in options if o > now]
    if future:
        return min(future)
    return min(options) + datetime.timedelta(days=1)


def _add_reminder(when, text):
    with _lock:
        items = _load(REMINDER_FILE)
        items.append({"when": when.isoformat(timespec="seconds"), "text": text, "done": False})
        pending = [r for r in items if not r.get("done")]
        finished = [r for r in items if r.get("done")][-10:]
        _save(REMINDER_FILE, finished + pending)


def _scheduler_loop():
    while True:
        fired = False
        try:
            with _lock:
                items = _load(REMINDER_FILE)
                now = datetime.datetime.now()
                changed = False
                for r in items:
                    if not r.get("done") and datetime.datetime.fromisoformat(r["when"]) <= now:
                        r["done"] = True
                        _due.append(r["text"])
                        changed = True
                        fired = True
                if changed:
                    _save(REMINDER_FILE, items)
            if fired and winsound:
                winsound.Beep(900, 250)
                winsound.Beep(1200, 250)
        except Exception:
            pass
        time.sleep(5)


def start_scheduler():
    threading.Thread(target=_scheduler_loop, daemon=True).start()


def due_reminders():
    return bool(_due)


def pop_due():
    with _lock:
        out = list(_due)
        _due.clear()
    return out


# ---------------------------------------------------------------------------
# Skills
# ---------------------------------------------------------------------------

def skill_reminder(t):
    # remind me [tomorrow] at 6 pm to submit the assignment
    m = re.match(r"remind me (?P<tom1>tomorrow )?at " + TIME + r"(?P<tom2> tomorrow)? to (?P<text>.+)$", t)
    if not m:
        # remind me to submit the assignment [tomorrow] at 6 pm
        m = re.match(r"remind me to (?P<text>.+?) (?P<tom1>tomorrow )?at " + TIME + r"(?P<tom2> tomorrow)?$", t)
    if m:
        tomorrow = bool(m.group("tom1") or m.group("tom2"))
        when = _next_time(int(m.group("h")), int(m.group("mi") or 0), m.group("ap"), tomorrow)
        if when is None:
            return None
        text = m.group("text")
        _add_reminder(when, text)
        return "You set a reminder for " + _describe(when) + " to " + text + ". Confirm it briefly, including the time."

    # remind me in 20 minutes to drink water
    m = re.match(r"remind me in (?P<n>\d+|an|a) (?P<u>second|minute|hour)s? to (?P<text>.+)$", t)
    if not m:
        # remind me to drink water in 20 minutes
        m = re.match(r"remind me to (?P<text>.+?) in (?P<n>\d+|an|a) (?P<u>second|minute|hour)s?$", t)
    if m:
        n = 1 if m.group("n") in ("an", "a") else int(m.group("n"))
        secs = n * UNITS[m.group("u")]
        if not 1 <= secs <= 7 * 24 * 3600:
            return None
        when = datetime.datetime.now() + datetime.timedelta(seconds=secs)
        text = m.group("text")
        _add_reminder(when, text)
        return "You set a reminder for " + _describe(when) + " to " + text + ". Confirm it briefly."
    return None


def skill_list_reminders(t):
    if re.match(r"(?:what's on my list|what are my reminders|read my reminders|what reminders do i have|do i have any reminders|list my reminders|any reminders)$", t):
        with _lock:
            items = [r for r in _load(REMINDER_FILE) if not r.get("done")]
        items.sort(key=lambda r: r["when"])
        if not items:
            return "They have no upcoming reminders. Tell them casually."
        parts = []
        for r in items[:5]:
            parts.append(_describe(datetime.datetime.fromisoformat(r["when"])) + ": " + r["text"])
        return "Their upcoming reminders are: " + "; ".join(parts) + ". Tell them casually."
    return None


def skill_notes(t):
    m = re.match(r"(?:note|make a note|take a note|write down|save a note)(?: that)? (.+)$", t)
    if m:
        text = m.group(1)
        with _lock:
            notes = _load(NOTES_FILE)
            notes.append({"time": datetime.datetime.now().isoformat(timespec="seconds"), "text": text})
            _save(NOTES_FILE, notes)
        return "You saved a note for them: " + text + ". Confirm it briefly."
    if re.match(r"(?:read my notes|what are my notes|show my notes|what notes do i have|read me my notes)$", t):
        with _lock:
            notes = _load(NOTES_FILE)
        if not notes:
            return "They have no saved notes. Tell them casually."
        last = [n["text"] for n in notes[-5:]]
        return "Their latest notes are: " + "; ".join(last) + ". Tell them casually."
    return None


def skill_open(t):
    m = re.match(r"(?:open|launch|start) (?:the )?([a-z]+)(?: app| website| site)?$", t)
    if m:
        name = m.group(1)
        if name in SITES:
            webbrowser.open(SITES[name])
            return "You just opened " + name.title() + " for them."
        if name in APPS:
            subprocess.Popen([APPS[name]])
            return "You just opened " + name.title() + " for them."
    return None


def skill_youtube(t):
    m = re.match(r"(?:search youtube for|search on youtube for|play|put on) (.+?)(?: on youtube)?$", t)
    if m:
        q = m.group(1)
        webbrowser.open("https://www.youtube.com/results?search_query=" + urllib.parse.quote_plus(q))
        return "You just searched YouTube for " + q + " and opened the results for them."
    return None


def skill_google(t):
    m = re.match(r"(?:search google for|search for|search|google|look up) (.+)$", t)
    if m:
        q = m.group(1)
        webbrowser.open("https://www.google.com/search?q=" + urllib.parse.quote_plus(q))
        return "You just searched Google for " + q + " for them."
    return None


def skill_time(t):
    if re.match(r"(?:what time is it|what's the time|what is the time|tell me the time|what's the time now)$", t):
        return "The time right now is " + _clock(datetime.datetime.now()) + ". Tell them casually."
    if re.match(r"(?:what's the date|what is the date|what day is it|what's today's date|what is today's date|what's today|what's the day)$", t):
        return "Today is " + datetime.datetime.now().strftime("%A, %d %B %Y") + ". Tell them casually."
    return None


def _ring(label):
    print("\n*** Timer finished:", label, "***")
    if winsound:
        for _ in range(3):
            winsound.Beep(1000, 400)


def skill_timer(t):
    m = re.match(r"(?:set (?:a |an )?(?:timer|alarm) for|timer for|remind me in) (\d+) (second|minute|hour)s?$", t)
    if m:
        n = int(m.group(1))
        secs = n * UNITS[m.group(2)]
        if 1 <= secs <= 24 * 3600:
            label = str(n) + " " + m.group(2) + ("s" if n != 1 else "")
            timer = threading.Timer(secs, _ring, args=(label,))
            timer.daemon = True
            timer.start()
            return "You set a timer for " + label + ". It will beep when it is done."
    return None


# The order matters: the first skill that understands the sentence wins.
SKILLS = [
    skill_reminder,
    skill_list_reminders,
    skill_notes,
    skill_timer,
    skill_time,
    skill_open,
    skill_youtube,
    skill_google,
]


def run(text):
    """If the sentence is a clear command, do it and return a short note for Mia. Otherwise return None."""
    t = _normalize(text)
    for skill in SKILLS:
        note = skill(t)
        if note:
            return note
    return None
