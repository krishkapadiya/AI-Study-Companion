# 🧠 Study OS — AI Study Companion

> An intelligent, AI-powered study companion and learning management platform built with **Streamlit**, **Claude AI (Anthropic)**, and **MongoDB Atlas**.

---

## 🌟 Features

### 🔐 Secure Authentication System
- Custom **Sign In**, **Sign Up**, and **Password Reset** flows — all within a single immersive split-screen card UI.
- Password hashing with `bcrypt` and real-time input validation (email, password strength, phone number).
- Custom `@st.dialog` modal for secure logout confirmation.

### 📊 Interactive Dashboard
- Personalized overview of recent activity, learning progress, and study statistics.
- Visualizations powered by `Pandas` and Streamlit's native charting.

### 🤖 AI Tutor
- Conversational AI assistant powered by **Anthropic Claude API**.
- Contextual Q&A, concept explanations, and interactive study help.
- Chat history saved to MongoDB per user session.

### 📄 PDF Q&A (RAG System)
- Upload study materials, textbooks, or notes in PDF format.
- Document parsing via `pypdf`, intelligent text chunking, and TF-IDF vector search via `scikit-learn`.
- Query your documents in natural language with AI-generated answers.
- PDF upload history tracked per user in the database.

### 📝 AI Quiz Generator
- Auto-generates customized practice quizzes (MCQ, True/False, Short Answer) from topics or PDF content.
- Full **Quiz Arena** mode with scoring, timer, and result tracking.
- Quiz history saved to MongoDB.

### 🃏 Flashcard Generator
- AI-generated flashcards from user topics or uploaded documents.
- Flashcard sets saved and managed per user.

### 🗺️ Mind Map Generator
- AI-powered visual mind map creation from study topics.
- Rendered interactively in the app.

### 📋 AI Notes Generator
- Summarizes documents or topics into structured, readable notes.
- Exportable as PDF via `export_pdf.py`.

### 🔍 Research Assistant
- AI-guided research helper for in-depth topic exploration.

### 📅 Smart Study Plan Generator
- Personalized study schedule based on goals, available hours, exam deadlines, and subjects.
- Study plans stored per user in MongoDB.

### 📈 Analytics & Progress Tracking
- Tracks quiz scores, study sessions, and activity logs.
- Per-user analytics stored in the `database/analytics.py` module.

### 👤 User Profile Management
- View and update preferences, study history, and security settings.

---

## 🛠️ Tech Stack & Libraries

### 🖼️ Frontend / UI Framework
| Library | Version | Purpose |
|---|---|---|
| `streamlit` | ≥ 1.40.0 | Main web app framework |
| `streamlit-option-menu` | Latest | Sidebar & top navigation menus |
| `st-annotated-text` | ≥ 4.0.1 | Highlighted text rendering in AI answers |

### 🤖 AI & Language Models
| Library | Version | Purpose |
|---|---|---|
| `anthropic` | ≥ 0.25.0 | Anthropic Claude API client (AI Tutor, Quiz, Plans, etc.) |

### 📄 Document Processing & RAG
| Library | Version | Purpose |
|---|---|---|
| `pypdf` | ≥ 4.0.0 | PDF parsing and text extraction |
| `scikit-learn` | ≥ 1.4.0 | TF-IDF vectorization and cosine similarity for RAG |

### 🗄️ Database
| Library | Version | Purpose |
|---|---|---|
| `pymongo` | Latest | MongoDB Atlas connection and all CRUD operations |
| `bcrypt` | ≥ 4.1.2 | Password hashing and verification |

### 📊 Data & Analytics
| Library | Version | Purpose |
|---|---|---|
| `pandas` | ≥ 2.2.3 | Data manipulation, analytics tables, and DataFrames |
| `numpy` | Latest | Numerical operations for embeddings & TF-IDF |

### ⚙️ Core Python (Standard Library)
| Module | Purpose |
|---|---|
| `os` | File path management and environment variable access |
| `time` | Timing, delays, and session timestamps |
| `json` | Parsing AI responses and config data |
| `re` | Regular expressions for validators |
| `datetime` | Date/time handling for study plans and scheduling |
| `io` | In-memory file buffers (PDF export) |
| `pickle` | Serialization for local vector store cache |

---

## 📂 Full Project Structure

```text
AI_STUDY_COMPANION/
│
├── app.py                        # 🚀 Main entry point — routing, auth UI, sidebar nav
├── requirements.txt              # 📦 Python package dependencies
├── README.md                     # 📖 Project documentation (this file)
├── test_api.py                   # 🔌 Anthropic API connection diagnostic script
│
├── .streamlit/
│   ├── config.toml               # 🎨 Streamlit theme (colors, font)
│   └── secrets.toml              # 🔑 API keys & DB credentials (NOT committed to Git)
│
├── assets/
│   ├── style.css                 # 🎨 Global custom CSS styles
│   ├── login_bg.jpg              # Background image for login screen
│   ├── login_image.jpeg          # Illustration for login card
│   ├── register_bg.jpg           # Background image for register screen
│   ├── register_image.jpeg       # Illustration for register card
│   ├── student_login.png         # Student illustration asset
│   ├── logo.png                  # App logo
│   ├── icons/                    # Icon assets
│   └── images/                   # General image assets
│
├── database/
│   ├── db.py                     # 🗄️ MongoDB Atlas connection & initialization
│   ├── users.py                  # 👤 User auth queries (create, verify, reset password)
│   ├── analytics.py              # 📈 User activity & progress analytics queries
│   ├── chat.py                   # 💬 AI Tutor chat history storage
│   ├── flashcards.py             # 🃏 Flashcard CRUD operations
│   ├── pdf_history.py            # 📄 PDF upload and query history
│   ├── quiz.py                   # 📝 Quiz results storage
│   └── study_plan.py             # 📅 Study plan persistence
│
├── src/
│   ├── ai/
│   │   ├── claude_client.py      # 🤖 Anthropic Claude API client wrapper
│   │   ├── rag_engine.py         # 🔍 Retrieval-Augmented Generation (TF-IDF search)
│   │   ├── quiz_engine.py        # 📝 Quiz generation prompts & parsing logic
│   │   ├── quiz_generator.py     # 📝 Extended quiz generation utilities
│   │   ├── plan_generator.py     # 📅 Study plan generation prompts
│   │   ├── flashcard_generator.py# 🃏 Flashcard generation prompts
│   │   ├── summary_generator.py  # 📋 Notes/summary generation prompts
│   │   ├── embeddings.py         # 🔢 Text embedding utilities
│   │   ├── vector_store.py       # 🗂️ Local TF-IDF vector index management
│   │   └── recommendation_engine.py # 💡 AI-based study recommendations
│   │
│   ├── auth/
│   │   ├── session.py            # 🔐 Session state init, login_user, logout_user
│   │   ├── login.py              # 🔑 Login form UI and logic
│   │   └── register.py           # 📝 Registration form UI and logic
│   │
│   ├── config/
│   │   ├── settings.py           # ⚙️ Global app settings and environment config
│   │   └── constants.py          # 📌 App-wide constants (model names, limits, etc.)
│   │
│   ├── pages/
│   │   ├── dashboard.py          # 📊 Main dashboard page
│   │   ├── ai_tutor.py           # 🤖 AI Tutor chat interface
│   │   ├── pdf_qa.py             # 📄 PDF upload and Q&A interface
│   │   ├── quiz_generator.py     # 📝 Quiz generation & arena page
│   │   ├── quiz_arena.py         # 🏟️ Interactive quiz-taking interface
│   │   ├── flashcards.py         # 🃏 Flashcard creation and study interface
│   │   ├── study_plan.py         # 📅 Study plan generator page
│   │   ├── notes_generator.py    # 📋 AI notes generation page
│   │   ├── mind_map.py           # 🗺️ AI mind map generator page
│   │   ├── research_assistant.py # 🔍 Research assistant page
│   │   └── profile.py            # 👤 User profile management page
│   │
│   └── utils/
│       ├── validators.py         # ✅ Email, password, phone validation
│       ├── pdf_reader.py         # 📄 PDF text extraction helper
│       ├── text_chunker.py       # ✂️ Text splitting into chunks for RAG
│       ├── document_loader.py    # 📂 Document loading utilities
│       ├── export_pdf.py         # 📤 Export notes/plans to PDF
│       └── helpers.py            # 🔧 Miscellaneous helper functions
│
├── uploads/                      # 📁 Temporary storage for user-uploaded PDF files
├── vector_store/                 # 🗂️ Local cached TF-IDF vector index files
└── tests/
    ├── test_auth.py              # 🧪 Auth unit tests
    ├── test_database.py          # 🧪 Database connection & query tests
    ├── test_pdf_qa.py            # 🧪 PDF parsing and RAG tests
    └── test_quiz.py              # 🧪 Quiz generation tests
```

---

## 🚀 Quick Start Guide

### 1. Prerequisites

- **Python 3.10+** installed on your system.
- A **MongoDB Atlas** account with a cluster created and your IP whitelisted.
- An **Anthropic API Key** (get one at [console.anthropic.com](https://console.anthropic.com)).

### 2. Clone the Repository

```bash
git clone https://github.com/your-username/AI_STUDY_COMPANION.git
cd AI_STUDY_COMPANION
```

### 3. Create & Activate a Virtual Environment *(Recommended)*

**Windows:**
```bash
python -m venv venv
.\venv\Scripts\activate
```

**macOS / Linux:**
```bash
python3 -m venv venv
source venv/bin/activate
```

### 4. Install Dependencies

```bash
pip install -r requirements.txt
```

This installs all required packages:

```
streamlit>=1.40.0
pandas>=2.2.3
bcrypt>=4.1.2
st-annotated-text>=4.0.1
anthropic>=0.25.0
pypdf>=4.0.0
scikit-learn>=1.4.0
```

> **Note**: `pymongo`, `numpy`, `streamlit-option-menu`, and other transitive dependencies are installed automatically.

---

## ⚙️ Environment Configuration

Create your Streamlit secrets file at `.streamlit/secrets.toml` with the following content:

```toml
# .streamlit/secrets.toml

ANTHROPIC_API_KEY = "sk-ant-api03-your-key-here"
MONGO_URI         = "mongodb+srv://<user>:<password>@cluster.mongodb.net/"
DB_NAME           = "study_os_db"
```

> ⚠️ **IMPORTANT**: Never commit `secrets.toml` to version control. Add `.streamlit/secrets.toml` to your `.gitignore`.

### MongoDB Atlas Setup
1. Create a free cluster at [cloud.mongodb.com](https://cloud.mongodb.com).
2. Add your current IP to the **Network Access** allowlist.
3. Create a database user with **Read & Write** permissions.
4. Copy your **Connection String** into `MONGO_URI` in `secrets.toml`.

---

## 🏃 Running the Application

```bash
streamlit run app.py
```

The app will automatically open in your browser at:
```
http://localhost:8501
```

---

## 🔌 API Diagnostic Tool

To verify your Anthropic API key and connection before running the app:

```bash
python test_api.py
```

This script checks:
- Installed `anthropic` library version
- API key format validation
- Live connection test to Anthropic servers
- Lists all models your key has access to

---

## 🎨 Theme & Styling

The app uses a custom dark theme defined in `.streamlit/config.toml`:

| Setting | Value |
|---|---|
| Primary Color | `#6366F1` (Indigo) |
| Background | `#0F172A` (Dark Navy) |
| Secondary Background | `#1E293B` (Slate) |
| Text Color | `#F8FAFC` (White) |
| Font | Sans Serif |

Additional custom styles are applied via `assets/style.css`.

---

## 🧪 Running Tests

```bash
# Run all tests
python -m pytest tests/

# Run a specific test file
python -m pytest tests/test_auth.py
python -m pytest tests/test_database.py
python -m pytest tests/test_pdf_qa.py
python -m pytest tests/test_quiz.py
```

---

## 🔒 Security Notes

- Passwords are **never stored in plain text** — bcrypt hashing is applied before saving to MongoDB.
- API keys are loaded from `.streamlit/secrets.toml` (never hardcoded in source files).
- User sessions are managed via Streamlit's `st.session_state` with explicit login/logout control.
- Uploaded PDFs are stored temporarily in `uploads/` and are not publicly accessible.

---

## 🤝 Contributing

1. Fork the repository.
2. Create a feature branch: `git checkout -b feature/your-feature-name`
3. Commit your changes: `git commit -m "feat: add your feature"`
4. Push to the branch: `git push origin feature/your-feature-name`
5. Open a Pull Request.

---

## 📄 License

This project is licensed under the **MIT License**.

---

## 👨‍💻 Built With ❤️ using

`Streamlit` · `Anthropic Claude` · `MongoDB Atlas` · `PyMongo` · `pypdf` · `scikit-learn` · `bcrypt` · `Pandas` · `Python 3.10+`
