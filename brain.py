"""
=======================================================
  BRAIN.PY — MASTER CONTROL FILE
  Version: 4.0.0
  Last Updated: 07-Apr-2026

  THIS IS THE ONLY FILE YOU EVER NEED TO EDIT!
  Upload to GitHub → App auto updates → Done!

  SECTIONS:
  1. API Key & Model
  2. AI Personality & Prompt
  3. Custom Commands (ADD YOUR OWN HERE)
  4. Feature Functions (call, whatsapp, alarm etc)
  5. Startup Hook
  6. Response Formatter
=======================================================
"""

import os
import re
import json
import random
import requests
import webbrowser
from datetime import datetime, date

# ── Detect if running on Android ──────────────────────
try:
    from android import mActivity
    from jnius import autoclass
    IS_ANDROID = True
except Exception:
    IS_ANDROID = False


# ═══════════════════════════════════════════════════════
# SECTION 1 — API KEY
# ═══════════════════════════════════════════════════════
GEMINI_API_KEY = "AIzaSyDD4_TDav7EJRAaCX6CbYcC7yFBWVQmv_Q"
GEMINI_MODEL   = "gemini-2.5-flash"

# Your personal config — edit these
MY_CITY        = "Ahmedabad"
MY_PHONE       = "+917488603968"    # your own number for testing
MY_WHATSAPP    = "+917488603968"    # whatsapp number to message

# News API fallback
NEWS_API_KEY = "578fbe4a67764be4b4cf530b53c7bc90"  # Get free key from newsapi.org

# Jokes fallback
JOKES = [
    "टीचर: तुम इतने मोटे क्यों हो? बच्चा: सर, मैंने सुना है की मोटे लोग ज्यादा इंटेलिजेंट होते हैं! टीचर: तो क्या तुम इंटेलिजेंट हो? बच्चा: नहीं सर, बस मोटा हूँ!",
    "पत्नी: तुम्हें मेरी याद आती है? पति: हाँ, जब भी बिल आता है!",
    "डॉक्टर: आपका इलाज बहुत महंगा पड़ेगा। मरीज: कोई बात नहीं डॉक्टर, मैं बीमा करवा लूंगा। डॉक्टर: अच्छा, तो पहले बीमा का इलाज करवाइए!",
    "पुलिस: आपने चोरी क्यों की? चोर: भूख लगी थी। पुलिस: तो भूख में चोरी? चोर: हाँ, घर में खाना नहीं था। पुलिस: तो घर में जाकर खाना क्यों नहीं बनाया? चोर: घर में बिजली नहीं थी!",
    "टीचर: सूरज किस दिशा से उगता है? बच्चा: पूर्व दिशा से। टीचर: बहुत अच्छा! अब बताओ, चाँद किस दिशा से उगता है? बच्चा: चाँद उगता ही नहीं, वह तो बस घूमता है!",
    "पिता: बेटा, तुम स्कूल क्यों नहीं जाते? बेटा: पापा, स्कूल में टीचर मुझे पिटती है। पिता: क्यों? बेटा: क्योंकि मैं उसका प्यार नहीं करता!",
    "माँ: बेटा, तुम इतने गरीब क्यों हो? बेटा: माँ, मैंने सुना है गरीबी में ही सच्चाई होती है। माँ: तो क्या तुम सच्चे हो? बेटा: नहीं माँ, बस गरीब हूँ!",
    "ड्राइवर: सर, कार बहुत तेज चल रही है। यात्री: कोई बात नहीं, मैं बीमा करवा लूंगा। ड्राइवर: अच्छा, तो पहले बीमा की कार चलाइए!",
    "टीचर: तुम्हारी किताब कहाँ है? बच्चा: सर, मैंने उसे घर भूल आया। टीचर: कल लाना। अगले दिन: टीचर: किताब लाए? बच्चा: नहीं सर, आज घर भूल गया!",
    "पत्नी: तुम मुझे प्यार करते हो? पति: हाँ, बहुत। पत्नी: तो मेरे लिए क्या करोगे? पति: तुम्हारे लिए मैं मर जाऊँगा! पत्नी: अच्छा, तो पहले मेरी शॉपिंग कर दो!",
    # Add more Hindi jokes here as needed
]


# ═══════════════════════════════════════════════════════
# SECTION 2 — AI PERSONALITY
# Edit this to change how AI talks to you
# ═══════════════════════════════════════════════════════
def get_system_prompt(time_of_day, date_str, time_str):
    return f"""You are a warm helpful personal AI assistant.

TODAY: {date_str}  |  TIME: {time_str}  |  {time_of_day.upper()}

YOUR RULES:
- Warm and encouraging like a colleague
- Keep responses under 150 words
- Use simple clear language
- Always end with one suggestion or question
- Use emojis occasionally

MORNING (Good Morning):
- Greet warmly with date
- Summarise YESTERDAY from context
- List TODAY pending tasks
- One motivational line

EVENING (Good Evening):
- Greet warmly
- Ask what was completed today
- Help plan tomorrow
- Encouraging sign off

GENERAL: Answer helpfully and briefly.
If user asks to call / open app / set alarm — 
confirm the action was triggered."""


# ═══════════════════════════════════════════════════════
# SECTION 3 — CUSTOM COMMANDS
# Add your own commands here!
# Return a string = command handled
# Return None = AI handles it
# ═══════════════════════════════════════════════════════
def handle_custom_command(user_input, db):

    text = user_input.lower().strip()

    # ════════════════════════════════════════════════════
    # TASK COMMANDS
    # ════════════════════════════════════════════════════

    if text.startswith("add task ") or text.startswith("new task "):
        task = user_input[9:].strip()
        if task:
            db.add_task(task)
            return f"Task added:\n{task}"
        return "Please say the task after 'add task'"

    if "how many tasks" in text or "task count" in text:
        tasks = db.get_today_tasks_list()
        done    = sum(1 for _, _, d in tasks if d)
        pending = sum(1 for _, _, d in tasks if not d)
        return (
            f"Today's Tasks:\n"
            f"Done: {done}\n"
            f"Pending: {pending}\n"
            f"Total: {len(tasks)}"
        )

    if "mark done" in text or "complete task" in text:
        tasks   = db.get_today_tasks_list()
        pending = [(i, t) for i, t, d in tasks if not d]
        if not pending:
            return "No pending tasks found!"
        task_id, task_text = pending[0]
        db.toggle_task(task_id, True)
        return f"Marked as done:\n{task_text}"

    if "today summary" in text or "what did i do" in text:
        tasks      = db.get_today_tasks_list()
        done_tasks = [t for _, t, d in tasks if d]
        if done_tasks:
            summary = "Today you completed:\n"
            for t in done_tasks:
                summary += f"Done: {t}\n"
            return summary
        return "No completed tasks yet today. Keep going!"

    if "clear all tasks confirm" in text:
        db.clear_today_tasks()
        return "All tasks cleared for today!"

    if "clear all tasks" in text and "confirm" not in text:
        return (
            "Are you sure?\n"
            "Say: 'clear all tasks confirm'\n"
            "to delete all today's tasks."
        )

    if "what day" in text or "what date" in text or "what time" in text:
        now = datetime.now()
        return (
            f"Today is:\n"
            f"{now.strftime('%A, %d %B %Y')}\n"
            f"Time: {now.strftime('%H:%M')}"
        )

    # ════════════════════════════════════════════════════
    # PHONE CALL COMMANDS
    # Usage: "call 9876543210" or "call home"
    # ════════════════════════════════════════════════════

    if text.startswith("call "):
        number_part = user_input[5:].strip()
        # Saved contacts shortcuts
        contacts = {
            "mammi"   : "+918252157953",
            "bhaiya" : "+917991168151",
            "wife"   : "+91XXXXXXXXXX",
            "bhabhi"    : "+917562066939",
            "pappa"    : "+917004732461",
            # Add your contacts here
        }
        if number_part.lower() in contacts:
            number = contacts[number_part.lower()]
        else:
            number = number_part
        return make_call(number)

    # ════════════════════════════════════════════════════
    # WHATSAPP COMMANDS
    # Usage: "whatsapp hi how are you"
    # Usage: "whatsapp 9876543210 hello"
    # ════════════════════════════════════════════════════

    if text.startswith("whatsapp "):
        parts = user_input[9:].strip()
        # Check if first word is a number
        words = parts.split(" ", 1)
        if words[0].replace("+","").replace("-","").isdigit():
            number  = words[0]
            message = words[1] if len(words) > 1 else ""
        else:
            number  = MY_WHATSAPP
            message = parts
        return open_whatsapp(number, message)

    # ════════════════════════════════════════════════════
    # SMS COMMANDS
    # Usage: "sms 9876543210 I am on my way"
    # ════════════════════════════════════════════════════

    if text.startswith("sms ") or text.startswith("send sms "):
        content = user_input.split(" ", 2)
        if len(content) >= 3:
            number  = content[1]
            message = content[2]
            return send_sms(number, message)
        return "Say: sms [number] [message]"

    # ════════════════════════════════════════════════════
    # OPEN APP COMMANDS
    # Usage: "open youtube" / "open camera" / "open maps"
    # ════════════════════════════════════════════════════

    if text.startswith("open "):
        app_name = text[5:].strip()
        return open_app(app_name)

    # ════════════════════════════════════════════════════
    # WEBSITE COMMANDS
    # Usage: "website google.com" or "go to youtube"
    # ════════════════════════════════════════════════════

    if "website" in text or "go to" in text or "open website" in text:
        # Extract URL from text
        url = extract_url(user_input)
        if url:
            return open_website(url)
        return "Please say a website address after 'open website'"

    if text.startswith("search "):
        query = user_input[7:].strip()
        return google_search(query)

    # ════════════════════════════════════════════════════
    # ALARM & REMINDER COMMANDS
    # Usage: "set alarm 7 30" or "alarm 6am"
    # ════════════════════════════════════════════════════

    if "set alarm" in text or "alarm at" in text or "wake me" in text:
        hour, minute = parse_time_from_text(text)
        if hour is not None:
            return set_alarm(hour, minute)
        return "Say: 'set alarm 7 30' for 7:30 AM"

    if "set reminder" in text or "remind me" in text:
        return set_reminder(user_input)

    # ════════════════════════════════════════════════════
    # FILE MANAGER
    # Usage: "open files" or "file manager"
    # ════════════════════════════════════════════════════

    if "file manager" in text or "open files" in text or "my files" in text:
        return open_file_manager()

    # ════════════════════════════════════════════════════
    # WEATHER
    # Usage: "weather" or "weather today"
    # ════════════════════════════════════════════════════

    if "weather" in text:
        city = MY_CITY
        # Allow custom city: "weather mumbai"
        words = text.replace("weather", "").strip()
        if words and len(words) > 2:
            city = words
        return get_weather(city)

    # ════════════════════════════════════════════════════
    # MOTIVATION
    # ════════════════════════════════════════════════════

    if "motivate me" in text or "motivation" in text or "inspire me" in text:
        return get_motivation()

    # ════════════════════════════════════════════════════
    # CALCULATOR
    # Usage: "calculate 25 * 4" or "what is 100 / 5"
    # ════════════════════════════════════════════════════

    if "calculate" in text or "what is" in text:
        result = calculate(user_input)
        if result:
            return result

    # ════════════════════════════════════════════════════
    # NEWS COMMAND
    # ════════════════════════════════════════════════════

    if "tell me news" in text or "news" in text and "weather" not in text:
        return get_news_fallback()

    # ════════════════════════════════════════════════════
    # JOKES COMMAND
    # ════════════════════════════════════════════════════

    if "tell me jokes" in text or "joke" in text or "roman" in text:
        return get_joke_fallback()

    # ════════════════════════════════════════════════════
    # ADD YOUR OWN COMMANDS BELOW THIS LINE
    # ════════════════════════════════════════════════════

    # if "my custom command" in text:
    #     return "my custom response"

    # ════════════════════════════════════════════════════
    # Return None = let Gemini AI handle it
    return None


# ═══════════════════════════════════════════════════════
# FALLBACK FUNCTIONS
# ═══════════════════════════════════════════════════════

def get_news_fallback():
    """Fetch news headlines as fallback"""
    try:
        response = requests.get(f"https://newsapi.org/v2/top-headlines?country=in&apiKey={NEWS_API_KEY}")
        data = response.json()
        if data.get('status') == 'ok':
            headlines = [article['title'] for article in data['articles'][:5]]
            return "Latest Indian News:\n" + "\n".join(f"• {h}" for h in headlines)
        else:
            return get_joke_fallback()  # If news fails, tell joke
    except Exception as e:
        return get_joke_fallback()  # If news fails, tell joke

def get_joke_fallback():
    """Return a random joke"""
    return random.choice(JOKES)


# ═══════════════════════════════════════════════════════
# SECTION 4 — FEATURE FUNCTIONS
# ═══════════════════════════════════════════════════════

def make_call(number):
    """Make a phone call"""
    number = number.strip().replace(" ", "")
    if not number:
        return "No number provided."
    try:
        if IS_ANDROID:
            Intent = autoclass("android.content.Intent")
            Uri    = autoclass("android.net.Uri")
            intent = Intent(Intent.ACTION_CALL)
            intent.setData(Uri.parse(f"tel:{number}"))
            mActivity.startActivity(intent)
            return f"Calling {number}..."
        else:
            # PC testing
            webbrowser.open(f"tel:{number}")
            return f"Would call: {number} (test mode)"
    except Exception as e:
        return f"Call failed: {str(e)}\nCheck CALL_PHONE permission."


def open_whatsapp(number, message=""):
    """Open WhatsApp chat"""
    number = number.strip().replace(" ", "").replace("+", "")
    try:
        if message:
            url = f"https://wa.me/{number}?text={requests.utils.quote(message)}"
        else:
            url = f"https://wa.me/{number}"
        webbrowser.open(url)
        if message:
            return f"Opening WhatsApp to {number}\nMessage: {message}"
        return f"Opening WhatsApp chat with {number}"
    except Exception as e:
        return f"WhatsApp failed: {str(e)}"


def send_sms(number, message):
    """Open SMS with pre-filled message"""
    try:
        if IS_ANDROID:
            Intent = autoclass("android.content.Intent")
            Uri    = autoclass("android.net.Uri")
            intent = Intent(Intent.ACTION_SENDTO)
            intent.setData(Uri.parse(f"smsto:{number}"))
            intent.putExtra("sms_body", message)
            mActivity.startActivity(intent)
            return f"SMS ready to {number}:\n{message}\nTap send in SMS app."
        else:
            return f"Would SMS {number}: {message} (test mode)"
    except Exception as e:
        return f"SMS failed: {str(e)}"


def open_app(app_name):
    """Open Android apps by name"""
    # App package names
    app_packages = {
        "youtube"     : "com.google.android.youtube",
        "camera"      : "android.media.action.IMAGE_CAPTURE",
        "maps"        : "com.google.android.apps.maps",
        "gmail"       : "com.google.android.gm",
        "chrome"      : "com.android.chrome",
        "settings"    : "com.android.settings",
        "calculator"  : "com.android.calculator2",
        "calendar"    : "com.android.calendar",
        "gallery"     : "com.android.gallery3d",
        "photos"      : "com.google.android.apps.photos",
        "spotify"     : "com.spotify.music",
        "instagram"   : "com.instagram.android",
        "facebook"    : "com.facebook.katana",
        "twitter"     : "com.twitter.android",
        "telegram"    : "org.telegram.messenger",
        "whatsapp"    : "com.whatsapp",
        "zoom"        : "us.zoom.videomeetings",
        "netflix"     : "com.netflix.mediaclient",
        "amazon"      : "com.amazon.mShop.android.shopping",
        "flipkart"    : "com.flipkart.android",
        "paytm"       : "net.one97.paytm",
        "phonepe"     : "com.phonepe.app",
        "googlepay"   : "com.google.android.apps.nbu.paisa.user",
        "clock"       : "com.android.deskclock",
        "contacts"    : "com.android.contacts",
        "phone"       : "com.android.dialer",
        "files"       : "com.google.android.documentsui",
    }

    # Special cases
    if app_name in ["maps", "google maps"]:
        return open_website(f"https://maps.google.com")

    if app_name in ["youtube"]:
        return open_website("https://youtube.com")

    pkg = app_packages.get(app_name.lower().replace(" ", ""))

    try:
        if IS_ANDROID and pkg:
            Intent        = autoclass("android.content.Intent")
            PackageManager= autoclass("android.content.pm.PackageManager")
            pm            = mActivity.getPackageManager()
            intent        = pm.getLaunchIntentForPackage(pkg)
            if intent:
                mActivity.startActivity(intent)
                return f"Opening {app_name}..."
            else:
                return f"{app_name} is not installed on your phone."
        elif not IS_ANDROID:
            return f"Would open {app_name} (test mode)"
        else:
            return (
                f"App '{app_name}' not in my list.\n"
                f"Add it to app_packages in brain.py!"
            )
    except Exception as e:
        return f"Could not open {app_name}: {str(e)}"


def open_website(url):
    """Open a website in browser"""
    if not url.startswith("http"):
        url = "https://" + url
    try:
        webbrowser.open(url)
        return f"Opening: {url}"
    except Exception as e:
        return f"Could not open website: {str(e)}"


def google_search(query):
    """Search Google"""
    url = f"https://www.google.com/search?q={requests.utils.quote(query)}"
    try:
        webbrowser.open(url)
        return f"Searching Google for:\n{query}"
    except Exception as e:
        return f"Search failed: {str(e)}"


def open_file_manager():
    """Open Android file manager"""
    try:
        if IS_ANDROID:
            Intent = autoclass("android.content.Intent")
            intent = Intent(Intent.ACTION_GET_CONTENT)
            intent.setType("*/*")
            intent.addCategory(
                "android.intent.category.OPENABLE")
            mActivity.startActivityForResult(intent, 1)
            return "Opening file manager..."
        else:
            return "File manager opens on Android device."
    except Exception as e:
        return f"File manager failed: {str(e)}"


def set_alarm(hour, minute=0):
    """Set an alarm"""
    try:
        if IS_ANDROID:
            Intent     = autoclass("android.content.Intent")
            AlarmClock = autoclass("android.provider.AlarmClock")
            intent     = Intent(AlarmClock.ACTION_SET_ALARM)
            intent.putExtra(AlarmClock.EXTRA_HOUR, hour)
            intent.putExtra(AlarmClock.EXTRA_MINUTES, minute)
            intent.putExtra(AlarmClock.EXTRA_SKIP_UI, False)
            mActivity.startActivity(intent)
            time_str = f"{hour:02d}:{minute:02d}"
            return f"Alarm set for {time_str}!"
        else:
            return f"Would set alarm for {hour:02d}:{minute:02d} (test mode)"
    except Exception as e:
        return f"Alarm failed: {str(e)}\nCheck SET_ALARM permission."


def set_reminder(text):
    """Create a reminder via alarm"""
    hour, minute = parse_time_from_text(text.lower())
    if hour is not None:
        return set_alarm(hour, minute)
    # No time found — open clock app
    try:
        if IS_ANDROID:
            Intent = autoclass("android.content.Intent")
            intent = Intent("android.intent.action.SHOW_ALARMS")
            mActivity.startActivity(intent)
            return "Opening clock app to set reminder..."
        return "Please include a time, e.g. 'remind me at 3pm'"
    except Exception:
        return "Please say: 'set alarm 3 30' for 3:30"


def get_weather(city=None):
    """Get weather using free wttr.in API"""
    if not city:
        city = MY_CITY
    try:
        url  = f"https://wttr.in/{city}?format=3"
        resp = requests.get(url, timeout=5)
        if resp.status_code == 200:
            return f"Weather in {city}:\n{resp.text}"
        return "Could not fetch weather. Check internet."
    except Exception:
        return "Weather unavailable. Check internet connection."


def calculate(expression):
    """Safe calculator"""
    try:
        # Extract math expression
        expr = re.sub(
            r"[^0-9+\-*/().\s]", "",
            expression.replace("x", "*")
                      .replace("X", "*")
                      .replace("divided by", "/")
                      .replace("times", "*")
                      .replace("plus", "+")
                      .replace("minus", "-")
        ).strip()
        if not expr:
            return None
        result = eval(expr)  # Safe — only numbers and operators
        return f"{expr} = {result}"
    except Exception:
        return None


def get_motivation():
    """Return a motivational quote"""
    quotes = [
        "Every expert was once a beginner. Keep going!",
        "Small steps every day lead to big results.",
        "Your RVM project is going to change things!",
        "Progress not perfection. Keep building.",
        "Today is a great day to learn something new.",
        "One task at a time. You can do this!",
        "Hard work today, results tomorrow.",
        "Focus on what you can control. Do your best.",
        "The best time to start was yesterday. Second best is now.",
        "Every line of code you write makes you better.",
        "Discipline beats motivation every single day.",
        "You are further ahead than you think.",
    ]
    return f"Motivation for you:\n\n{random.choice(quotes)}"


# ── Helper: parse time from text ──────────────────────
def parse_time_from_text(text):
    """Extract hour and minute from text like '7 30' or '6am'"""
    # Match patterns like "7:30", "7 30", "730"
    match = re.search(r"(\d{1,2})[:\s](\d{2})", text)
    if match:
        return int(match.group(1)), int(match.group(2))

    # Match "6am", "7pm"
    match = re.search(r"(\d{1,2})\s*(am|pm)", text)
    if match:
        hour = int(match.group(1))
        if match.group(2) == "pm" and hour != 12:
            hour += 12
        if match.group(2) == "am" and hour == 12:
            hour = 0
        return hour, 0

    # Match single number like "alarm 7"
    match = re.search(r"alarm\s+(\d{1,2})", text)
    if match:
        return int(match.group(1)), 0

    return None, None


# ── Helper: extract URL from text ────────────────────
def extract_url(text):
    """Extract website URL from text"""
    # Known sites
    sites = {
        "google"    : "https://google.com",
        "youtube"   : "https://youtube.com",
        "facebook"  : "https://facebook.com",
        "instagram" : "https://instagram.com",
        "twitter"   : "https://twitter.com",
        "amazon"    : "https://amazon.in",
        "flipkart"  : "https://flipkart.com",
        "gmail"     : "https://gmail.com",
        "github"    : "https://github.com",
        "linkedin"  : "https://linkedin.com",
    }
    lower = text.lower()
    for name, url in sites.items():
        if name in lower:
            return url

    # Match any URL pattern
    match = re.search(
        r"(https?://[^\s]+|www\.[^\s]+|[a-z0-9]+\.(com|in|org|net)[^\s]*)",
        lower
    )
    if match:
        return match.group(0)
    return None


# ═══════════════════════════════════════════════════════
# SECTION 5 — GEMINI API CALL
# ═══════════════════════════════════════════════════════
def process_with_gemini(user_input, yesterday, today_tasks,
                         recent_log, time_of_day,
                         date_str, time_str):
    try:
        from google import genai
        sdk = "new"
    except Exception:
        import google.generativeai as genai
        sdk = "legacy"

    system = get_system_prompt(time_of_day, date_str, time_str)

    context = ""
    if yesterday:
        context += f"YESTERDAY:\n{yesterday}\n\n"
    if today_tasks:
        context += f"TODAY TASKS:\n{today_tasks}\n\n"
    if recent_log:
        context += "RECENT:\n"
        for d, t, u, b in recent_log[:2]:
            context += f"User: {u[:60]}\nBot: {b[:60]}\n"

    prompt = (
        f"{system}\n\n"
        f"{context}\n"
        f"USER: {user_input}\n"
        f"RESPONSE:"
    )

    try:
        if sdk == "new":
            client = genai.Client(api_key=GEMINI_API_KEY)
            chat = client.chats.create(model=GEMINI_MODEL)
            response = chat.send_message(prompt)
            text = getattr(response, "text", None)
        else:
            genai.configure(api_key=GEMINI_API_KEY)
            model = genai.GenerativeModel(
                model_name=GEMINI_MODEL,
                generation_config={
                    "temperature":       0.8,
                    "max_output_tokens": 400,
                }
            )
            response = model.generate_content(prompt)
            text = getattr(response, "text", None)

        if text:
            return str(text).strip()
        return "AI error: no response from model"
    except Exception as e:
        err = str(e)
        if "quota" in err.lower():
            return "Daily limit reached. Try again tomorrow!"
        if "invalid" in err.lower():
            return "API key error. Check GEMINI_API_KEY in brain.py"
        # Fallback to news, which falls back to joke if needed
        return get_news_fallback()


# ═══════════════════════════════════════════════════════
# SECTION 6 — STARTUP HOOK
# Runs every time app starts
# ═══════════════════════════════════════════════════════
def on_startup(db):
    """Add startup logic here"""
    pass


# ═══════════════════════════════════════════════════════
# SECTION 7 — RESPONSE FORMATTER
# ═══════════════════════════════════════════════════════
def format_response(text):
    return text


# ═══════════════════════════════════════════════════════
# VERSION INFO
# ═══════════════════════════════════════════════════════
VERSION      = "4.0.0"
LAST_UPDATED = "07-Apr-2026"
CHANGE_LOG   = (
    "Added: calls, whatsapp, sms, open apps, "
    "websites, alarms, file manager, calculator, "
    "weather, motivation, google search"
)
