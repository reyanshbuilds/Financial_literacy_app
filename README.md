# AI Financial Literacy App

An interactive, child-friendly financial literacy learning app built with **Python** and **Streamlit**. The app helps children ages **5–14** explore money management through courses, quizzes, savings goals, rewards, audio support, and an AI financial coach.

> **Project status:** This README describes the supplied `Financialapp2.py` entry point. The course modules and lesson generator it imports were not included, so their internal behavior and any additional dependencies have not been verified.

## Features

- **Account registration and login:** Create an account with a username, password, and age (5–14).
- **Progressive learning:** Explore Money, Budgeting, and Banking courses. Budgeting unlocks after Money reaches 100% progress; Banking unlocks after Budgeting reaches 100%.
- **Lessons and quizzes:** Dedicated lesson lists, warmups, lessons, quizzes, and results screens are routed through separate course modules.
- **XP and levels:** Track experience points and levels (`level = XP // 100`). Creating a goal awards 20 XP; course modules may award XP through the shared helpers.
- **Savings goals:** Set goals, describe motivations and challenges, record deposits, and view savings history.
- **AI goal estimates:** Claude generates child-friendly estimates based on goal details and recorded savings.
- **AI financial coach:** Ask questions about saving, spending, banking, investing, credit, and debt. Responses are prompted to match the registered child's age.
- **Audio playback:** Listen to screen text and goal estimates using Google Text-to-Speech (`gTTS`).
- **Local persistence:** User records, XP, goals, and course progress are stored in `accounts.json`.
- **Custom interface:** Warm colors, rounded buttons, and a Streamlit navigation flow.

## Technology Stack

- Python
- [Streamlit](https://streamlit.io/) for the web interface and session state
- [Anthropic Python SDK](https://github.com/anthropics/anthropic-sdk-python) for Claude API requests
- [gTTS](https://pypi.org/project/gTTS/) for text-to-speech
- Python standard library: `json`, `os`, `io`

## Project Structure

The entry point imports the following modules. Ensure they exist in your project:

```text
project-root/
├── Financialapp2.py
├── accounts.json                 # Created automatically on first run
├── .streamlit/
│   └── secrets.toml             # Local API key; do not commit
└── AIFinancialLiteracyApp/
    ├── Courses/
    │   └── lesson_generator.py
    └── Screens/
        ├── money_course.py
        ├── budgeting_course.py
        └── banking_course.py
```

The imported modules must provide:

- `Courses.lesson_generator`: `generate_child_lesson`, `generate_quiz`
- `Screens.money_course`: `money_lessons_screen`, `money_warmup_screen`, `money_lesson_screen`, `money_quiz_screen`, `money_quiz_result_screen`
- `Screens.budgeting_course`: `budgeting_lessons_screen`, `budgeting_warmup_screen`, `budgeting_lesson_screen`, `budgeting_quiz_screen`, `budgeting_quiz_result_screen`
- `Screens.banking_course`: `banking_lessons_screen`, `banking_warmup_screen`, `banking_lesson_screen`, `banking_quiz_screen`, `banking_quiz_result_screen`

## Getting Started

### 1. Prerequisites

- Python 3 installed
- An Anthropic API key for AI features
- Internet access for API-based AI and text-to-speech services
- The additional `AIFinancialLiteracyApp` modules shown above

### 2. Set up a virtual environment

From the project root:

```bash
python -m venv .venv
```

Activate it:

**Windows (PowerShell):**

```powershell
.venv\Scripts\Activate.ps1
```

**macOS / Linux:**

```bash
source .venv/bin/activate
```

### 3. Install dependencies

```bash
python -m pip install streamlit anthropic gTTS
```

> Other dependencies may be needed by the separate course modules; inspect those modules before treating this as a complete requirements list.

### 4. Configure the Claude API key

Create `.streamlit/secrets.toml` in the project root:

```toml
CLAUDE_API_KEY = "your_anthropic_api_key_here"
```

**Never commit API keys to Git.** Add `.streamlit/secrets.toml` to `.gitignore`.

### 5. Run the app

```bash
streamlit run Financialapp2.py
```

Open the local URL displayed by Streamlit in your browser.

## How to Use

1. **Register:** Choose a username, password, and age.
2. **Log in:** Enter your account credentials.
3. **Learn:** Start with the Money course. Complete it to unlock Budgeting, then complete Budgeting to unlock Banking.
4. **Track rewards:** View XP and level on the home and course selection screens.
5. **Create a goal:** Enter what you want to save for, a goal type, cost, earnings, motivation, and potential challenge.
6. **Record savings:** Add deposits to a goal and review its history and AI-generated estimate.
7. **Ask the coach:** Enter a money-related question for a child-friendly AI response.
8. **Listen:** Use the audio buttons on supported screens.

## Data Storage

The app automatically creates `accounts.json` if it does not exist. It stores usernames, passwords, ages, XP, goals, and course progress. Data is local to the filesystem where the Streamlit app runs.

**Important security limitation:** The current implementation stores passwords in **plain text**. It is suitable only as an early prototype, **not for real child accounts or public deployment**. Before deploying, implement secure password hashing, stronger authentication, privacy protections, and appropriate parental consent and child-data safeguards. Do not commit `accounts.json` to version control.

A suggested `.gitignore`:

```gitignore
.venv/
__pycache__/
*.pyc
.streamlit/secrets.toml
accounts.json
```

## Known Limitations

- The entry point depends on course and lesson-generator modules that must be present separately.
- The code initializes progress fields for Investing and Credit, but does **not** expose corresponding course screens in the supplied router.
- The goal progress bar currently uses a fixed `$100` denominator rather than the goal's entered cost.
- The goals page labels a numeric input as adding or removing money, but the provided UI only performs **deposits**.
- Goal cost and earnings are accepted as free-form text rather than validated currency amounts.
- AI goal estimates are generated via API requests and may be inaccurate; they are educational, not financial advice.
- AI requests and audio generation may fail without network access or valid service credentials.
- JSON-file storage and plaintext passwords are not appropriate for multi-user production deployment.

## Potential Improvements

- Secure authentication and encrypted or appropriately protected user data
- Database-backed storage instead of a local JSON file
- Parent/guardian controls and privacy safeguards
- More robust goal calculations and withdrawal support
- Additional Investing and Credit course screens
- Tests for login, progress updates, goals, and navigation
- A pinned `requirements.txt` after all modules are reviewed

## Educational Disclaimer

This application is intended for **financial education**, not personalized financial, investment, or legal advice. AI-generated answers and estimates should be reviewed by a trusted adult or educator.

## License

No license was supplied with the source code. Add a `LICENSE` file if you intend to distribute the project under a specific license.
