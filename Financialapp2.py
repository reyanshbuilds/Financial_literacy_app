import streamlit as st
import json
import os
import anthropic
from gtts import gTTS
import io

# ============================================================
#  INITIALIZE HELPERS
# ============================================================
if "helpers" not in st.session_state:
    st.session_state["helpers"] = {}

from AIFinancialLiteracyApp.Courses.lesson_generator import generate_child_lesson, generate_quiz

# Import course screens
from AIFinancialLiteracyApp.Screens.money_course import (
    money_lessons_screen,
    money_warmup_screen,
    money_lesson_screen,
    money_quiz_screen,
    money_quiz_result_screen
)
from AIFinancialLiteracyApp.Screens.budgeting_course import (
    budgeting_lessons_screen,
    budgeting_warmup_screen,
    budgeting_lesson_screen,
    budgeting_quiz_screen,
    budgeting_quiz_result_screen,
)
from AIFinancialLiteracyApp.Screens.banking_course import (
    banking_lessons_screen,
    banking_warmup_screen,
    banking_lesson_screen,
    banking_quiz_screen,
    banking_quiz_result_screen
)

# ============================================================
#  GLOBAL CSS
# ============================================================
st.markdown("""
<style>
    .stApp { background-color: #fff7e6 !important; }

    h1, h2, h3 {
        color:#D97706 !important;
        font-family: 'Arial Rounded MT Bold', sans-serif;
    }

    p, label, span {
        color: #5A3E1B !important;
        font-size: 18px;
    }

    .stButton>button {
        background-color: #F59E0B;
        color: white;
        border-radius: 12px;
        padding: 10px 20px;
        font-size: 18px;
        font-weight: bold;
        border: none;
        box-shadow: 0px 4px 8px rgba(0,0,0,0.2);
        transition: 0.2s;
    }

    .stButton>button:hover {
        background-color: #D97706;
        transform: scale(1.05);
    }

    /* ⭐ FIX: Text inside input boxes is now visible */
    .stTextInput>div>div>input {
        border-radius: 10px;
        border: 2px solid #F59E0B;
        padding: 10px;
        background-color: #FFF3D6;
        color: #5A3E1B !important;      /* <-- FIXED */
        caret-color: #D97706 !important;
    }

    /* Selectbox text color fix */
    .stSelectbox>div>div {
        border-radius: 10px;
        border: 2px solid #F59E0B;
        background-color: #FFF3D6;
        color: #5A3E1B !important;      /* <-- FIXED */
    }

    /* Radio buttons text fix */
    .stRadio>div {
        background-color: #FFF3D6;
        padding: 10px;
        border-radius: 10px;
        border: 2px solid #F59E0B;
        color: #5A3E1B !important;      /* <-- FIXED */
    }

    audio { filter: drop-shadow(0px 3px 4px rgba(0,0,0,0.3)); }

    /* FIX WHITE LESSON TEXT */
    html, body, p, span, div, li, label {
        color: #5A3E1B !important;
    }

    /* Streamlit Markdown containers */
    .stMarkdown, .stMarkdown p, .stMarkdown span, .stMarkdown li,
    .stMarkdown div, .stMarkdown div p, .stMarkdown div span,
    .stText, .stText p, .stText span, .stText li,
    .stMarkdownContainer, .stMarkdownContainer p, .stMarkdownContainer span {
        color: #5A3E1B !important;
    }

</style>
""", unsafe_allow_html=True)


# ============================================================
#  AUDIO HELPERS
# ============================================================
@st.cache_resource
def cached_audio(text: str):
    mp3 = io.BytesIO()
    tts = gTTS(text=text, lang="en", slow=False)
    tts.write_to_fp(mp3)
    mp3.seek(0)
    return mp3

def play_screen_audio(text: str, key: str):
    """One audio button that plays ALL text on the screen."""
    if st.button("🔊 Listen to this screen", key=key):
        st.audio(cached_audio(text), format="audio/mp3")

# Register globally
st.session_state["helpers"]["play_screen_audio"] = play_screen_audio

# ============================================================
#  JSON STORAGE
# ============================================================
ACCOUNTS_FILE = "accounts.json"

if not os.path.exists(ACCOUNTS_FILE):
    with open(ACCOUNTS_FILE, "w") as f:
        json.dump([], f)

def load_accounts():
    with open(ACCOUNTS_FILE, "r") as f:
        return json.load(f)

def save_accounts(accounts):
    with open(ACCOUNTS_FILE, "w") as f:
        json.dump(accounts, f, indent=4)

def save_progress(username, course, value):
    accounts = load_accounts()
    for a in accounts:
        if a["username"] == username:
            if "progress" not in a:
                a["progress"] = {}
            a["progress"][course] = value
            save_accounts(accounts)
            return

def load_base_lesson(path):
    abs_path = os.path.join(os.path.dirname(__file__), path)
    with open(abs_path, "r", encoding="utf-8") as f:
        return f.read()

# ============================================================
#  XP HELPERS
# ============================================================
def add_xp(username, amount):
    accounts = load_accounts()
    for a in accounts:
        if a["username"] == username:
            a["xp"] = a.get("xp", 0) + amount
            save_accounts(accounts)
            return a["xp"]
    return None

def get_xp(username):
    accounts = load_accounts()
    for a in accounts:
        if a["username"] == username:
            return a.get("xp", 0)
    return 0

def get_level(xp):
    return xp // 100

def get_day_text(full_text, day):
    sections = full_text.split("============================================================")
    index = day - 1
    if index < len(sections):
        return sections[index].strip()
    return ""

# ============================================================
#  GOAL HELPERS
# ============================================================
def add_goal(username, goal_text, goal_type, amount_needed, saved_amount, reason, challenge):
    accounts = load_accounts()
    for a in accounts:
        if a["username"] == username:
            if "goals" not in a:
                a["goals"] = []
            a["goals"].append({
                "goal": goal_text,
                "type": goal_type,
                "amount_needed": amount_needed,
                "saved_amount": 0.0,
                "reason": reason,
                "challenge": challenge,
                "history": [],
                "earnings_text": "",
            })
            save_accounts(accounts)
            return True
    return False

def get_goals(username):
    accounts = load_accounts()
    for a in accounts:
        if a["username"] == username:
            return a.get("goals", [])
    return []

def update_goal_amount(username, goal_index, amount_change):
    accounts = load_accounts()
    for a in accounts:
        if a["username"] == username:
            goal = a["goals"][goal_index]
            goal["saved_amount"] = max(0, goal["saved_amount"] + amount_change)
            goal["history"].append(amount_change)
            save_accounts(accounts)
            return goal["saved_amount"]
    return None

# ============================================================
#  NAVIGATION
# ============================================================
def go(screen):
    st.session_state.next_screen = screen
    st.rerun()

if "next_screen" in st.session_state:
    st.session_state.screen = st.session_state.next_screen
    del st.session_state.next_screen

# ============================================================
#  REGISTER HELPERS FOR COURSE MODULES
# ============================================================
st.session_state["helpers"].update({
    "load_accounts": load_accounts,
    "save_accounts": save_accounts,
    "add_xp": add_xp,
    "get_xp": get_xp,
    "get_level": get_level,
    "load_base_lesson": load_base_lesson,
    "get_day_text": get_day_text,
    "save_progress": save_progress,
    "play_screen_audio": play_screen_audio,
    "go": go,
})

# ============================================================
#  SESSION DEFAULTS
# ============================================================
if "screen" not in st.session_state:
    st.session_state.screen = "login"

if "current_user" not in st.session_state:
    st.session_state.current_user = None

if "logged_in" not in st.session_state:
    st.session_state.logged_in = False

if "money_progress" not in st.session_state:
    st.session_state.money_progress = 0

if "budget_progress" not in st.session_state:
    st.session_state.budget_progress = 0

if "banking_progress" not in st.session_state:
    st.session_state.banking_progress = 0

if "current_day" not in st.session_state:
    st.session_state.current_day = 1

# ============================================================
#  LOGIN PAGE
# ============================================================
def login_page():
    audio = play_screen_audio

    title_text = "Login"
    st.title(title_text)

    full_text = title_text

    username = st.text_input("Name")
    password = st.text_input("Password", type="password")

    full_text += f"\nName\nPassword"

    audio(full_text, "audio_login_screen")

    if st.button("Login"):
        accounts = load_accounts()
        user = next((a for a in accounts if a["username"] == username and a["password"] == password), None)

        if user:
            st.session_state.logged_in = True
            st.session_state.current_user = user

            st.session_state.money_progress = user.get("progress", {}).get("money", 0)
            st.session_state.budget_progress = user.get("progress", {}).get("budget", 0)
            st.session_state.banking_progress = user.get("progress", {}).get("banking", 0)

            go("home")

        else:
            st.error("Invalid username or password.")

    if st.button("Go to Register"):
        go("register")

# ============================================================
#  REGISTER PAGE
# ============================================================
def register_page():
    audio = play_screen_audio

    title_text = "Register"
    st.title(title_text)

    username = st.text_input("Choose a username")
    password = st.text_input("Choose a password", type="password")
    age = st.selectbox("Age", list(range(5, 15)))

    full_text = f"{title_text}\nChoose a username\nChoose a password\nAge options"

    audio(full_text, "audio_register_screen")

    if st.button("Create Account"):
        accounts = load_accounts()

        if any(a["username"] == username for a in accounts):
            st.error("Username already exists.")
        else:
            accounts.append({
                "username": username,
                "password": password,
                "age": age,
                "xp": 0,
                "goals": [],
                "progress": {
                    "money": 0,
                    "budget": 0,
                    "banking": 0,
                    "investing": 0,
                    "credit": 0
                }
            })
            save_accounts(accounts)
            st.success("Account created!")
            go("login")

    if st.button("Back to Login"):
        go("login")

# ============================================================
#  HOME PAGE
# ============================================================
def home_page():
    audio = play_screen_audio

    title_text = "Home"
    st.title(title_text)

    user = st.session_state.current_user
    xp = get_xp(user["username"])
    level = get_level(xp)

    xp_text = f"You have {xp} XP and are level {level}."
    st.write(f"⭐ XP: **{xp}** | 🏆 Level: **{level}**")

    full_text = f"{title_text}\n{xp_text}\nLearn\nGoals\nCoach\nLogout"

    audio(full_text, "audio_home_screen")

    col1, col2, col3 = st.columns(3)

    with col1:
        if st.button("📘 Learn"):
            go("courses")

    with col2:
        if st.button("🎯 Goals"):
            go("goals")

    with col3:
        if st.button("🤝 Coach"):
            go("coach")

    st.markdown("---")

    if st.button("Logout"):
        st.session_state.logged_in = False
        st.session_state.current_user = None
        go("login")

# ============================================================
#  COURSE SELECTION
# ============================================================
def course_screen():
    audio = play_screen_audio

    title_text = "Choose your course"
    st.title("📚 " + title_text)

    user = st.session_state.current_user
    xp = get_xp(user["username"])
    level = get_level(xp)

    xp_text = f"You have {xp} XP and are level {level}."
    st.write(f"⭐ XP: **{xp}** | 🏆 Level: **{level}**")

    full_text = f"{title_text}\n{xp_text}\nMoney Course\nBudgeting Course\nBanking Course"

    audio(full_text, "audio_course_screen")

    if st.button("💵 Money Course"):
        go("money_lessons")

    if st.session_state.money_progress >= 100:
        if st.button("📊 Budgeting Course"):
            go("budget_lessons")
    else:
        st.button("📊 Budgeting Course (Locked)")
        st.info("Complete Money Course to unlock Budgeting!")

    if st.session_state.budget_progress >= 100:
        if st.button("🏦 Banking Course"):
            go("banking_lessons")
    else:
        st.button("🏦 Banking Course (Locked)")
        st.info("Complete Budgeting to unlock Banking!")

    if st.button("Back to Home"):
        go("home")

# ============================================================
#  COACH PAGE
# ============================================================
def coach_page():
    audio = play_screen_audio

    title_text = "Your AI Financial Literacy Coach"
    st.title("🤝 " + title_text)

    user = st.session_state.current_user
    accounts = load_accounts()
    age = next(a["age"] for a in accounts if a["username"] == user["username"])

    client = anthropic.Anthropic(api_key=st.secrets["ADD YOUR API KEY HERE"])

    intro_text = (
        f"Ask me anything about money — saving, spending, banks, investing, credit, debt, "
        f"or how money works in real life. Every answer will be explained in a way a {age}-year-old can understand."
    )
    st.write(intro_text)

    full_text = f"{title_text}\n{intro_text}\nAsk your coach a question"

    audio(full_text, "audio_coach_screen")

    question = st.text_input("Ask your coach a question:")

    if st.button("Ask"):
        if question.strip() == "":
            st.error("Please type a question first.")
        else:
            prompt = (
                question
                + f"\n\nExplain this to a {age}-year-old in simple, friendly language."
            )

            try:
                response = client.messages.create(
                    model="claude-haiku-4-5-20251001",
                    max_tokens=500,
                    messages=[{"role": "user", "content": prompt}]
                )

                answer = response.content[0].text

                st.success(answer)

            except Exception as e:
                st.error(f"Error contacting Claude: {e}")

    if st.button("Back to Home"):
        go("home")

# ============================================================
#  GOALS PAGE
# ============================================================
def goals_page():
    audio = play_screen_audio

    title_text = "Goal Progress Tracker"
    st.title("🎯 " + title_text)

    user = st.session_state.current_user
    accounts = load_accounts()
    age = next(a["age"] for a in accounts if a["username"] == user["username"])

    full_text = f"{title_text}\nCreate a New Goal\nYour Goals"

    audio(full_text, "audio_goals_screen")

    st.markdown("## ➕ Create a New Goal")

    with st.expander("Start a new goal"):
        goal_name = st.text_input("What do you want to save for?")
        goal_type = st.selectbox("Goal type:", ["Saving Goal", "Spending Goal", "Investment Habit", "Long-Term Goal"])
        cost_text = st.text_input("How much does it cost? (Write anything)")
        earnings_text = st.text_input("How much do you earn? (Write anything)")
        reason = st.text_input("Why do you want this goal?")
        challenge = st.text_input("What challenges might make this hard?")

        if st.button("Create Goal"):
            add_goal(
                user["username"],
                goal_name,
                goal_type,
                cost_text,
                0.0,
                reason,
                challenge
            )

            accounts = load_accounts()
            for a in accounts:
                if a["username"] == user["username"]:
                    a["goals"][-1]["earnings_text"] = earnings_text
                    save_accounts(accounts)

            add_xp(user["username"], 20)
            st.success("Goal created! You earned 20 XP.")
            st.rerun()

    st.markdown("---")
    st.markdown("## 📁 Your Goals")

    goals = get_goals(user["username"])

    if not goals:
        st.info("You have no goals yet.")
        if st.button("Back to Home"):
            go("home")
        return

    client = anthropic.Anthropic(api_key=st.secrets["CLAUDE_API_KEY"])

    for i, g in enumerate(goals):
        st.subheader(g["goal"])

        st.write(f"Type: {g['type']}")
        st.write(f"Cost: {g.get('amount_needed')}")
        st.write(f"Earnings: {g.get('earnings_text')}")
        st.write(f"Reason: {g.get('reason')}")
        st.write(f"Challenge: {g.get('challenge')}")

        saved = g.get("saved_amount", 0.0)
        st.write(f"**Saved:** ${saved:.2f}")
        st.progress(min(saved / 100, 1.0))

        deposit = st.number_input(f"Add or Remove money to '{g['goal']}'", min_value=0.0, key=f"dep{i}")
        if st.button(f"Deposit to {g['goal']}", key=f"dep_btn{i}"):
            update_goal_amount(user["username"], i, deposit)
            st.rerun()

        prompt = f"""
A {age}-year-old child has this goal:

Goal: {g['goal']}
Cost (child wrote): {g['amount_needed']}
Earnings (child wrote): {g.get('earnings_text')}
Reason: {g['reason']}
Challenge: {g['challenge']}
Saved so far: {saved}

Give a simple, friendly estimate of how long it might take to reach this goal.
Use kid-friendly language.
"""

        response = client.messages.create(
    model="claude-haiku-4-5-20251001",
    max_tokens=200,
    messages=[{"role": "user", "content": prompt}]
)

        estimate = response.content[0].text
        st.info(estimate)

        # ONE audio button for the estimate
        play_screen_audio(estimate, f"audio_goal_estimate_{i}")

        hist_title = "Savings History"
        st.markdown("### " + hist_title)
        play_screen_audio(hist_title, f"audio_goal_history_title_{i}")

        st.write(g.get("history", []))

        st.markdown("---")

    if st.button("Back to Home"):
        go("home")

# ============================================================
#  ROUTER
# ============================================================
def main():
    screen = st.session_state.screen

    if screen == "login":
        login_page()
    elif screen == "register":
        register_page()
    elif screen == "home":
        home_page()
    elif screen == "courses":
        course_screen()

    # Money
    elif screen == "money_lessons":
        money_lessons_screen()
    elif screen == "money_warmup":
        money_warmup_screen()
    elif screen == "money_lesson":
        money_lesson_screen()
    elif screen == "money_quiz":
        money_quiz_screen()
    elif screen == "money_quiz_result":
        money_quiz_result_screen()

    # Budgeting
    elif screen == "budget_lessons":
        budgeting_lessons_screen()
    elif screen == "budget_warmup":
        budgeting_warmup_screen()
    elif screen == "budget_lesson":
        budgeting_lesson_screen()
    elif screen == "budget_quiz":
        budgeting_quiz_screen()
    elif screen == "budget_quiz_result":
        budgeting_quiz_result_screen()

    # Banking
    elif screen == "banking_lessons":
        banking_lessons_screen()
    elif screen == "banking_warmup":
        banking_warmup_screen()
    elif screen == "banking_lesson":
        banking_lesson_screen()
    elif screen == "banking_quiz":
        banking_quiz_screen()
    elif screen == "banking_quiz_result":
        banking_quiz_result_screen()

    # Coach & Goals
    elif screen == "coach":
        coach_page()
    elif screen == "goals":
        goals_page()

    else:
        st.error("Unknown screen.")
        play_screen_audio("Unknown screen.", "audio_unknown_screen")

main()

    
