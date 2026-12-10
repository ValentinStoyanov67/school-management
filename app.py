import os
import sqlite3
import hashlib
import secrets
from datetime import date, datetime, timedelta

import bcrypt
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st
from dotenv import load_dotenv

load_dotenv()

# ============================================================
# AI SCHOOL MANAGEMENT SYSTEM 2.0
# Single-file Streamlit application
# ============================================================

st.set_page_config(
    page_title="NEXUS | School Management",
    page_icon="🎓",
    layout="wide",
    initial_sidebar_state="expanded",
)

DB_PATH = os.getenv("SCHOOL_DB_PATH", "school_management.db")
APP_NAME = "NEXUS"
try:
    TEACHER_CODE = st.secrets.get("SCHOOL_TEACHER_CODE", os.getenv("SCHOOL_TEACHER_CODE", ""))
except Exception:
    TEACHER_CODE = os.getenv("SCHOOL_TEACHER_CODE", "")

# ----------------------------- DESIGN -----------------------------

def inject_css(theme: str):
    dark = theme == "Dark"
    bg = "#080d19" if dark else "#f3f6fc"
    panel = "#101827" if dark else "#ffffff"
    panel2 = "#151f31" if dark else "#edf2fb"
    text = "#f2f6ff" if dark else "#17233b"
    muted = "#91a0b8" if dark else "#697991"
    border = "rgba(148,163,184,.13)" if dark else "rgba(30,50,80,.10)"
    st.markdown(f"""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700;800&family=Manrope:wght@400;500;600;700;800&display=swap');
    :root {{ --bg:{bg}; --panel:{panel}; --panel2:{panel2}; --text:{text}; --muted:{muted}; --line:{border}; --accent:#6685ff; }}
    html, body, [class*="css"] {{ font-family:'DM Sans',sans-serif; }}
    .stApp {{ background:radial-gradient(ellipse at 82% 0%, rgba(71,99,220,.13), transparent 34%), var(--bg); color:var(--text); }}
    [data-testid="stHeader"] {{ background:transparent; }}
    [data-testid="stToolbar"] {{ right:1rem; }}
    .block-container {{ padding-top:2rem; padding-bottom:3.5rem; max-width:1480px; }}
    h1,h2,h3,h4 {{ font-family:'Manrope',sans-serif; letter-spacing:-.045em; color:var(--text); }}
    h1 {{ font-weight:800; }}
    p, label, .stMarkdown {{ color:var(--text); }}
    .muted,.welcome-small {{ color:var(--muted); }}

    /* Navigation */
    [data-testid="stSidebar"] {{ background:linear-gradient(180deg,{panel} 0%, {bg} 100%); border-right:1px solid var(--line); }}
    [data-testid="stSidebar"] > div:first-child {{ padding-top:1.6rem; }}
    [data-testid="stSidebar"] * {{ color:var(--text); }}
    [data-testid="stSidebar"] [data-testid="stRadio"] > label {{ color:var(--muted); font-size:.68rem; font-weight:800; letter-spacing:.16em; }}
    [data-testid="stSidebar"] [role="radiogroup"] {{ gap:5px; }}
    [data-testid="stSidebar"] [role="radiogroup"] label {{ border:1px solid transparent; border-radius:12px; padding:9px 12px; transition:all .18s ease; }}
    [data-testid="stSidebar"] [role="radiogroup"] label:hover {{ background:rgba(102,133,255,.09); border-color:var(--line); }}
    [data-testid="stSidebar"] [role="radiogroup"] label:has(input:checked) {{ background:linear-gradient(100deg,rgba(102,133,255,.20),rgba(102,133,255,.06)); border-color:rgba(102,133,255,.27); }}
    .brand-mark {{ display:flex; align-items:center; gap:12px; font-family:'Manrope',sans-serif; font-weight:800; font-size:1.3rem; letter-spacing:-.05em; }}
    .brand-icon {{ width:42px;height:42px;border-radius:14px;display:grid;place-items:center;color:white;background:linear-gradient(135deg,#5278ff,#8b5cf6);box-shadow:0 9px 25px rgba(82,120,255,.32); }}

    /* Hero and content surfaces */
    .hero {{ background:linear-gradient(112deg,#253c91 0%,#465ed1 48%,#754dd1 100%); border:1px solid rgba(255,255,255,.16); border-radius:26px; padding:34px 36px; color:white; position:relative; overflow:hidden; box-shadow:0 22px 65px rgba(50,72,170,.25); animation:rise .55s ease both; }}
    .hero:before {{ content:""; position:absolute; width:360px;height:360px;right:-95px;top:-210px;border-radius:50%;border:1px solid rgba(255,255,255,.24);box-shadow:0 0 0 34px rgba(255,255,255,.045),0 0 0 72px rgba(255,255,255,.035),0 0 0 112px rgba(255,255,255,.025); }}
    .hero:after {{ content:"✦"; position:absolute; right:12%;bottom:10%;font-size:3.5rem;color:rgba(255,255,255,.16); }}
    .hero h1 {{ color:white; font-size:clamp(2rem,4vw,2.8rem); margin:9px 0 8px; line-height:1.08; }}
    .hero p {{ color:rgba(255,255,255,.82); margin:0; font-size:.98rem; }}
    .eyebrow {{ font-size:.68rem; text-transform:uppercase; letter-spacing:.19em; font-weight:800; opacity:.78; }}
    .metric-card {{ background:linear-gradient(145deg,var(--panel),var(--panel2)); border:1px solid var(--line); border-radius:19px; padding:21px 22px; min-height:132px; box-shadow:0 12px 30px rgba(0,0,0,.07); animation:rise .5s ease both; transition:transform .2s,border-color .2s,box-shadow .2s; }}
    .metric-card:hover {{ transform:translateY(-4px); border-color:rgba(102,133,255,.4); box-shadow:0 18px 36px rgba(30,50,100,.13); }}
    .metric-label {{ color:var(--muted); font-size:.78rem; font-weight:700; letter-spacing:.02em; }}
    .metric-value {{ color:var(--text); font-size:2rem; font-weight:800; margin-top:9px; letter-spacing:-.06em; }}
    .metric-foot {{ color:var(--muted); font-size:.74rem; margin-top:4px; }}
    .section-card {{ background:var(--panel); border:1px solid var(--line); border-radius:20px; padding:22px; margin-bottom:16px; box-shadow:0 10px 28px rgba(0,0,0,.045); }}
    .pill {{ display:inline-block; padding:6px 11px; border-radius:999px; background:rgba(102,133,255,.14); color:#91aaff; font-size:.72rem; font-weight:800; letter-spacing:.03em; }}
    .welcome-small {{ font-size:.84rem; }}

    /* Inputs, buttons and data */
    div.stButton > button, div.stFormSubmitButton > button {{ border-radius:12px; border:1px solid var(--line); font-weight:700; min-height:44px; transition:all .18s ease; }}
    div.stButton > button[kind="primary"], div.stFormSubmitButton > button[kind="primary"] {{ background:linear-gradient(110deg,#5578ff,#8058e8); border:0; color:white; box-shadow:0 8px 22px rgba(85,120,255,.22); }}
    div.stButton > button:hover, div.stFormSubmitButton > button:hover {{ transform:translateY(-2px); border-color:#7892ff; box-shadow:0 9px 22px rgba(102,133,255,.17); }}
    .stTextInput input,.stTextArea textarea,.stNumberInput input,.stDateInput input,.stTimeInput input {{ border-radius:12px !important; background:var(--panel2) !important; border-color:var(--line) !important; min-height:44px; }}
    [data-baseweb="select"] > div {{ border-radius:12px !important; background:var(--panel2) !important; border-color:var(--line) !important; }}
    [data-testid="stDataFrame"] {{ border:1px solid var(--line); border-radius:16px; overflow:hidden; }}
    .stTabs [data-baseweb="tab-list"] {{ gap:7px; background:var(--panel2); padding:6px; border:1px solid var(--line); border-radius:14px; }}
    .stTabs [data-baseweb="tab"] {{ border-radius:10px; padding:9px 16px; }}
    .stTabs [aria-selected="true"] {{ background:rgba(102,133,255,.18); }}
    [data-testid="stExpander"] {{ border:1px solid var(--line); border-radius:14px; overflow:hidden; }}
    [data-testid="stMetric"] {{ background:var(--panel); border:1px solid var(--line); padding:16px 18px; border-radius:16px; }}
    [data-testid="stAlert"] {{ border-radius:14px; }}
    .stPlotlyChart {{ border:1px solid var(--line); border-radius:18px; padding:8px; background:var(--panel); }}

    /* Login */
    .login-visual {{ min-height:540px; height:100%; padding:38px; border-radius:28px; color:white; background:radial-gradient(circle at 85% 15%,rgba(255,255,255,.2),transparent 25%),linear-gradient(145deg,#172b68,#435bd1 55%,#7449c7); position:relative; overflow:hidden; display:flex; flex-direction:column; justify-content:space-between; box-shadow:0 25px 70px rgba(46,67,155,.25); }}
    .login-visual:after {{ content:""; position:absolute; width:330px;height:330px;right:-100px;bottom:-150px;border:1px solid rgba(255,255,255,.25);border-radius:50%;box-shadow:0 0 0 35px rgba(255,255,255,.06),0 0 0 75px rgba(255,255,255,.04); }}
    .login-visual h1 {{ color:white;font-size:3rem;line-height:1.03;letter-spacing:-.07em;margin:22px 0 14px; }}
    .login-visual p {{ color:rgba(255,255,255,.78);max-width:390px;line-height:1.7; }}
    .login-kicker {{ font-size:.7rem;letter-spacing:.2em;font-weight:800;color:#cbd6ff; }}
    .login-feature {{ display:inline-flex;align-items:center;gap:9px;padding:10px 13px;border:1px solid rgba(255,255,255,.2);background:rgba(255,255,255,.09);border-radius:12px;color:white;font-size:.82rem;margin:5px 5px 0 0; }}
    [data-testid="stVerticalBlockBorderWrapper"] {{ background:var(--panel);border:1px solid var(--line);border-radius:26px;padding:22px 24px;box-shadow:0 18px 55px rgba(0,0,0,.08); }}
    .login-panel h2 {{ margin:0 0 5px;font-size:1.7rem; }}
    .live-dot {{ display:inline-block;width:8px;height:8px;border-radius:50%;background:#20c997;margin-right:8px;box-shadow:0 0 0 5px rgba(32,201,151,.12); }}
    @keyframes rise {{ from {{opacity:0;transform:translateY(12px)}} to {{opacity:1;transform:translateY(0)}} }}
    footer {{ visibility:hidden; }}
    @media(max-width:850px) {{ .block-container{{padding-top:1rem}} .login-visual{{min-height:300px;padding:26px}} .login-visual h1{{font-size:2.2rem}} .hero{{padding:25px}} }}
    </style>
    """, unsafe_allow_html=True)


# ----------------------------- DATABASE -----------------------------

def db():
    conn = sqlite3.connect(DB_PATH, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def init_db():
    conn = db()
    conn.executescript("""
    CREATE TABLE IF NOT EXISTS users(
      id INTEGER PRIMARY KEY AUTOINCREMENT,
      full_name TEXT NOT NULL,
      email TEXT NOT NULL UNIQUE,
      password_hash BLOB NOT NULL,
      role TEXT NOT NULL CHECK(role IN ('teacher','student')),
      class_name TEXT DEFAULT '',
      created_at TEXT NOT NULL
    );
    CREATE TABLE IF NOT EXISTS lessons(
      id INTEGER PRIMARY KEY AUTOINCREMENT,
      title TEXT NOT NULL, subject TEXT NOT NULL, class_name TEXT NOT NULL,
      teacher_id INTEGER NOT NULL, description TEXT DEFAULT '',
      lesson_date TEXT NOT NULL, created_at TEXT NOT NULL,
      FOREIGN KEY(teacher_id) REFERENCES users(id)
    );
    CREATE TABLE IF NOT EXISTS homework(
      id INTEGER PRIMARY KEY AUTOINCREMENT,
      title TEXT NOT NULL, subject TEXT NOT NULL, class_name TEXT NOT NULL,
      teacher_id INTEGER NOT NULL, description TEXT DEFAULT '',
      due_date TEXT NOT NULL, created_at TEXT NOT NULL,
      FOREIGN KEY(teacher_id) REFERENCES users(id)
    );
    CREATE TABLE IF NOT EXISTS grades(
      id INTEGER PRIMARY KEY AUTOINCREMENT,
      student_id INTEGER NOT NULL, teacher_id INTEGER NOT NULL,
      subject TEXT NOT NULL, grade REAL NOT NULL, note TEXT DEFAULT '',
      grade_date TEXT NOT NULL,
      FOREIGN KEY(student_id) REFERENCES users(id),
      FOREIGN KEY(teacher_id) REFERENCES users(id)
    );
    CREATE TABLE IF NOT EXISTS attendance(
      id INTEGER PRIMARY KEY AUTOINCREMENT,
      student_id INTEGER NOT NULL, teacher_id INTEGER NOT NULL,
      class_date TEXT NOT NULL, status TEXT NOT NULL,
      subject TEXT DEFAULT '',
      UNIQUE(student_id,class_date,subject),
      FOREIGN KEY(student_id) REFERENCES users(id),
      FOREIGN KEY(teacher_id) REFERENCES users(id)
    );
    CREATE TABLE IF NOT EXISTS announcements(
      id INTEGER PRIMARY KEY AUTOINCREMENT,
      title TEXT NOT NULL, body TEXT NOT NULL, author_id INTEGER NOT NULL,
      created_at TEXT NOT NULL,
      FOREIGN KEY(author_id) REFERENCES users(id)
    );
    CREATE TABLE IF NOT EXISTS chat_messages(
      id INTEGER PRIMARY KEY AUTOINCREMENT,
      user_id INTEGER NOT NULL, role TEXT NOT NULL, content TEXT NOT NULL,
      created_at TEXT NOT NULL,
      FOREIGN KEY(user_id) REFERENCES users(id)
    );
    """)
    conn.commit()
    conn.close()


def query(sql, params=(), one=False):
    conn = db()
    cur = conn.execute(sql, params)
    rows = cur.fetchall()
    conn.close()
    if one:
        return rows[0] if rows else None
    return rows


def execute(sql, params=()):
    conn = db()
    cur = conn.execute(sql, params)
    conn.commit()
    last_id = cur.lastrowid
    conn.close()
    return last_id


def now_str():
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")


def hash_password(password: str) -> bytes:
    return bcrypt.hashpw(password.encode("utf-8"), bcrypt.gensalt())


def verify_password(password: str, stored_hash) -> bool:
    try:
        return bcrypt.checkpw(password.encode("utf-8"), bytes(stored_hash))
    except Exception:
        return False


init_db()


# ----------------------------- HELPERS -----------------------------

def user_by_email(email):
    return query("SELECT * FROM users WHERE lower(email)=lower(?)", (email.strip(),), one=True)


def get_students(class_name=None):
    if class_name:
        return query("SELECT * FROM users WHERE role='student' AND class_name=? ORDER BY full_name", (class_name,))
    return query("SELECT * FROM users WHERE role='student' ORDER BY full_name")


def class_options():
    rows = query("SELECT DISTINCT class_name FROM users WHERE role='student' AND class_name<>'' ORDER BY class_name")
    return [r["class_name"] for r in rows]


def teacher_classes():
    return class_options() or ["8A", "8B", "9A"]


def get_student_id_for_user(user):
    return user["id"]


def metric(label, value, foot="", icon="✦"):
    st.markdown(f"""
    <div class="metric-card">
      <div class="metric-label">{icon} &nbsp;{label}</div>
      <div class="metric-value">{value}</div>
      <div class="metric-foot">{foot}</div>
    </div>
    """, unsafe_allow_html=True)


def page_header(title, subtitle, tag="NEXUS WORKSPACE"):
    st.markdown(f"""
    <div style="margin-bottom:22px">
      <div class="eyebrow" style="color:var(--muted)">{tag}</div>
      <h1 style="margin:5px 0 3px 0">{title}</h1>
      <div class="welcome-small">{subtitle}</div>
    </div>
    """, unsafe_allow_html=True)


def empty_state(title, message):
    st.markdown(f"""
    <div class="section-card" style="text-align:center;padding:35px 20px">
      <div style="font-size:2rem">✧</div>
      <h3>{title}</h3>
      <p class="muted">{message}</p>
    </div>
    """, unsafe_allow_html=True)


def safe_rerun():
    st.rerun()


def get_groq_client():
    """Create a Groq client through its OpenAI-compatible API endpoint."""
    key = ""
    try:
        key = st.secrets.get("GROQ_API_KEY", "")
    except Exception:
        pass
    if not key:
        key = os.getenv("GROQ_API_KEY", "")
    if not key:
        return None
    try:
        from openai import OpenAI
        return OpenAI(
            api_key=key,
            base_url="https://api.groq.com/openai/v1",
        )
    except Exception:
        return None


def get_groq_model():
    """Read an optional model override; use a current production model by default."""
    try:
        model = st.secrets.get("GROQ_MODEL", "")
    except Exception:
        model = ""
    return model or os.getenv("GROQ_MODEL", "openai/gpt-oss-120b")


def logout():
    for key in ["user_id", "page", "chat_input"]:
        st.session_state.pop(key, None)
    safe_rerun()


# ----------------------------- AUTH -----------------------------

def auth_screen():
    left, right = st.columns([1.05, 0.95], gap="large", vertical_alignment="center")
    with left:
        st.markdown("""
        <div class="login-visual">
          <div>
            <div class="login-kicker">✦ THE NEXT GENERATION OF SCHOOL</div>
            <h1>Learning,<br>connected.</h1>
            <p>A smarter space for lessons, progress and communication. Everything your school needs, in one beautifully organized place.</p>
          </div>
          <div>
            <span class="login-feature">✧ AI learning assistant</span>
            <span class="login-feature">◫ Progress tracking</span>
            <span class="login-feature">↗ One connected platform</span>
            <div style="margin-top:30px;color:rgba(255,255,255,.58);font-size:.72rem;letter-spacing:.12em;font-weight:700">NEXUS · SCHOOL MANAGEMENT</div>
          </div>
        </div>
        """, unsafe_allow_html=True)
    with right:
        with st.container(border=True):
            st.markdown("""
            <div style="margin-bottom:22px">
              <div class="pill">WELCOME TO NEXUS</div>
              <h2 style="margin-top:14px">Your school space.</h2>
              <div class="welcome-small">Sign in or create an account to continue.</div>
            </div>
            """, unsafe_allow_html=True)
            login_tab, register_tab = st.tabs(["Sign in", "Create account"])
            with login_tab:
                with st.form("login_form"):
                    email = st.text_input("Email address", placeholder="you@school.com")
                    password = st.text_input("Password", type="password", placeholder="Your password")
                    submitted = st.form_submit_button("Continue to NEXUS  →", use_container_width=True, type="primary")
                if submitted:
                    user = user_by_email(email)
                    if user and verify_password(password, user["password_hash"]):
                        st.session_state.user_id = user["id"]
                        st.session_state.page = "Dashboard"
                        safe_rerun()
                    else:
                        st.error("Incorrect email or password.")
            with register_tab:
                with st.form("register_form"):
                    full_name = st.text_input("Full name", placeholder="Alex Smith")
                    new_email = st.text_input("Email address", placeholder="alex@example.com")
                    new_password = st.text_input("Create password", type="password", help="Use at least 8 characters.")
                    role = st.selectbox("I am a...", ["Student", "Teacher"])
                    class_name = st.text_input("Class / group", placeholder="8B", help="For students.")
                    teacher_code = ""
                    if role == "Teacher":
                        teacher_code = st.text_input("Teacher invitation code", type="password")
                    create = st.form_submit_button("Create my account  →", use_container_width=True, type="primary")
                if create:
                    if not full_name.strip() or not new_email.strip() or len(new_password) < 8:
                        st.error("Enter your name, a valid email and a password of at least 8 characters.")
                    elif user_by_email(new_email):
                        st.error("An account with this email already exists.")
                    elif role == "Teacher" and (not TEACHER_CODE or teacher_code != TEACHER_CODE):
                        st.error("Teacher registration is locked. The school administrator must configure SCHOOL_TEACHER_CODE.")
                    else:
                        execute(
                            "INSERT INTO users(full_name,email,password_hash,role,class_name,created_at) VALUES(?,?,?,?,?,?)",
                            (full_name.strip(), new_email.strip().lower(), hash_password(new_password),
                             role.lower(), class_name.strip() if role == "Student" else "", now_str())
                        )
                        st.success("Account created! You can now sign in.")
    st.markdown('<div style="text-align:center;margin-top:22px" class="welcome-small">NEXUS is a demonstration school platform. Do not enter sensitive personal information.</div>', unsafe_allow_html=True)


# ----------------------------- DASHBOARDS -----------------------------

def render_hero(user, subtitle):
    first = user["full_name"].split()[0]
    today = date.today().strftime("%A, %d %B %Y")
    st.markdown(f"""
    <div class="hero">
      <div class="eyebrow">YOUR SCHOOL, IN ONE PLACE</div>
      <h1>Welcome back, {first} ✨</h1>
      <p>{subtitle} &nbsp;·&nbsp; {today}</p>
    </div>
    """, unsafe_allow_html=True)


def teacher_dashboard(user):
    students = get_students()
    student_count = len(students)
    lessons = query("SELECT COUNT(*) AS n FROM lessons", one=True)["n"]
    homework = query("SELECT COUNT(*) AS n FROM homework", one=True)["n"]
    avg = query("SELECT AVG(grade) AS a FROM grades", one=True)["a"]
    avg_text = f"{avg:.2f}" if avg is not None else "—"
    render_hero(user, "Your teaching overview is ready.")
    st.write("")
    cols = st.columns(4)
    with cols[0]: metric("Students", student_count, "Registered learners", "♙")
    with cols[1]: metric("Lessons", lessons, "Learning sessions created", "▤")
    with cols[2]: metric("Assignments", homework, "Homework items", "✎")
    with cols[3]: metric("Average grade", avg_text, "Across recorded grades", "★")
    st.write("")
    left, right = st.columns([1.45, 1])
    with left:
        st.markdown("### Learning activity")
        grade_rows = query("SELECT subject, AVG(grade) AS average FROM grades GROUP BY subject ORDER BY subject")
        if grade_rows:
            df = pd.DataFrame([dict(r) for r in grade_rows])
            fig = px.bar(df, x="subject", y="average", color="subject",
                         range_y=[0, 6], text_auto=".2f")
            fig.update_layout(showlegend=False, height=300, margin=dict(l=5,r=5,t=15,b=5),
                              paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
                              font_color="#9aa9c2", yaxis_title="Average grade", xaxis_title="")
            st.plotly_chart(fig, use_container_width=True)
        else:
            empty_state("No grade data yet", "Add grades to see class performance analytics.")
    with right:
        st.markdown("### Upcoming homework")
        items = query("SELECT title,subject,due_date,class_name FROM homework ORDER BY due_date LIMIT 5")
        if items:
            for item in items:
                st.markdown(f"""
                <div class="section-card" style="padding:13px 15px;margin-bottom:9px">
                  <b>{item['title']}</b><br>
                  <span class="muted">{item['subject']} · {item['class_name']}</span><br>
                  <span class="pill">Due {item['due_date']}</span>
                </div>""", unsafe_allow_html=True)
        else:
            st.info("No homework has been created yet.")
    st.markdown("### Latest announcements")
    announcements = query("""SELECT a.title,a.body,a.created_at,u.full_name
                             FROM announcements a JOIN users u ON a.author_id=u.id
                             ORDER BY a.id DESC LIMIT 3""")
    if announcements:
        for a in announcements:
            st.markdown(f"**{a['title']}**  ·  <span class='muted'>{a['created_at'][:10]} by {a['full_name']}</span>\n\n{a['body']}", unsafe_allow_html=True)
            st.divider()
    else:
        st.caption("No announcements yet.")


def student_dashboard(user):
    sid = user["id"]
    grades = query("SELECT subject,grade,grade_date FROM grades WHERE student_id=? ORDER BY grade_date DESC", (sid,))
    homework = query("SELECT title,subject,due_date,description FROM homework WHERE class_name=? ORDER BY due_date", (user["class_name"],))
    avg = sum([g["grade"] for g in grades]) / len(grades) if grades else None
    upcoming = [h for h in homework if h["due_date"] >= date.today().isoformat()]
    attendance = query("SELECT status FROM attendance WHERE student_id=?", (sid,))
    present = sum(1 for a in attendance if a["status"] == "Present")
    attendance_rate = (present / len(attendance) * 100) if attendance else None
    render_hero(user, "Here is your personal learning space.")
    st.write("")
    cols = st.columns(4)
    with cols[0]: metric("Class", user["class_name"] or "—", "Your learning group", "⌂")
    with cols[1]: metric("Average grade", f"{avg:.2f}" if avg is not None else "—", "Your current average", "★")
    with cols[2]: metric("Upcoming tasks", len(upcoming), "Assignments to complete", "✎")
    with cols[3]: metric("Attendance", f"{attendance_rate:.0f}%" if attendance_rate is not None else "—", "Recorded attendance", "✓")
    st.write("")
    left, right = st.columns([1.25, 1])
    with left:
        st.markdown("### My grade history")
        if grades:
            df = pd.DataFrame([dict(g) for g in grades])
            fig = px.line(df.sort_values("grade_date"), x="grade_date", y="grade",
                          color="subject", markers=True)
            fig.update_layout(height=290, margin=dict(l=5,r=5,t=15,b=5),
                              paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
                              font_color="#9aa9c2", yaxis=dict(range=[2,6],title="Grade"),
                              xaxis_title="")
            st.plotly_chart(fig, use_container_width=True)
        else:
            empty_state("Your progress starts here", "Your grades will appear here when teachers add them.")
    with right:
        st.markdown("### Next deadlines")
        if upcoming:
            for h in upcoming[:5]:
                st.markdown(f"""
                <div class="section-card" style="padding:13px 15px;margin-bottom:9px">
                  <b>{h['title']}</b><br><span class="muted">{h['subject']}</span><br>
                  <span class="pill">Due {h['due_date']}</span>
                </div>""", unsafe_allow_html=True)
        else:
            st.info("No upcoming homework for your class.")
    st.markdown("### Latest grades")
    if grades:
        st.dataframe(pd.DataFrame([{"Subject":g["subject"],"Grade":g["grade"],"Date":g["grade_date"]} for g in grades[:8]]),
                     use_container_width=True, hide_index=True)
    else:
        st.caption("No grades have been recorded yet.")


# ----------------------------- MODULES -----------------------------

def students_page(user):
    page_header("Students", "Manage learner profiles and class groups.")
    if user["role"] != "teacher":
        st.info("Student directory is available to teachers only.")
        return
    students = get_students()
    classes = teacher_classes()
    tab1, tab2 = st.tabs(["Directory", "Add student"])
    with tab1:
        search = st.text_input("Search students", placeholder="Search by name, email or class")
        filtered = [s for s in students if search.lower() in f"{s['full_name']} {s['email']} {s['class_name']}".lower()]
        if filtered:
            st.dataframe(pd.DataFrame([{"Name":s["full_name"],"Email":s["email"],"Class":s["class_name"]} for s in filtered]),
                         use_container_width=True, hide_index=True)
        else:
            empty_state("No students found", "Try another search or add a student account.")
    with tab2:
        with st.form("add_student"):
            name = st.text_input("Full name")
            email = st.text_input("Email")
            password = st.text_input("Temporary password", type="password")
            class_name = st.text_input("Class", placeholder="8B")
            submitted = st.form_submit_button("Create student account")
        if submitted:
            if not name or not email or len(password) < 8 or not class_name:
                st.error("Complete all fields. Password must be at least 8 characters.")
            elif user_by_email(email):
                st.error("This email is already registered.")
            else:
                execute("INSERT INTO users(full_name,email,password_hash,role,class_name,created_at) VALUES(?,?,?,?,?,?)",
                        (name.strip(),email.strip().lower(),hash_password(password),"student",class_name.strip(),now_str()))
                st.success("Student account created.")


def lessons_page(user):
    page_header("Lessons", "Plan, publish and explore classroom learning.")
    if user["role"] == "teacher":
        with st.expander("＋ Create a lesson", expanded=False):
            with st.form("lesson_form"):
                title = st.text_input("Lesson title")
                subject = st.text_input("Subject")
                class_name = st.text_input("Class / group", placeholder="8B")
                lesson_date = st.date_input("Lesson date", value=date.today())
                description = st.text_area("Description and learning objectives")
                submitted = st.form_submit_button("Publish lesson")
            if submitted:
                if title and subject and class_name:
                    execute("INSERT INTO lessons(title,subject,class_name,teacher_id,description,lesson_date,created_at) VALUES(?,?,?,?,?,?,?)",
                            (title,subject,class_name,user["id"],description,lesson_date.isoformat(),now_str()))
                    st.success("Lesson published.")
                    safe_rerun()
                else:
                    st.error("Title, subject and class are required.")
    if user["role"] == "student":
        rows = query("SELECT l.*,u.full_name AS teacher FROM lessons l JOIN users u ON u.id=l.teacher_id WHERE l.class_name=? ORDER BY lesson_date DESC",
                     (user["class_name"],))
    else:
        rows = query("SELECT l.*,u.full_name AS teacher FROM lessons l JOIN users u ON u.id=l.teacher_id ORDER BY lesson_date DESC")
    if not rows:
        empty_state("No lessons yet", "Published lessons will appear here.")
    for lesson in rows:
        with st.container():
            st.markdown(f"""
            <div class="section-card">
              <span class="pill">{lesson['subject']} · {lesson['class_name']}</span>
              <h3 style="margin:10px 0 4px">{lesson['title']}</h3>
              <p class="muted">{lesson['description'] or 'No description provided.'}</p>
              <small class="muted">📅 {lesson['lesson_date']} &nbsp; · &nbsp; 👤 {lesson['teacher']}</small>
            </div>""", unsafe_allow_html=True)


def homework_page(user):
    page_header("Homework", "Assignments, deadlines and learning tasks.")
    if user["role"] == "teacher":
        with st.expander("＋ Create assignment"):
            with st.form("homework_form"):
                title = st.text_input("Assignment title")
                subject = st.text_input("Subject")
                class_name = st.text_input("Class / group", placeholder="8B")
                due = st.date_input("Due date", value=date.today()+timedelta(days=7))
                description = st.text_area("Instructions")
                submitted = st.form_submit_button("Publish assignment")
            if submitted:
                if title and subject and class_name:
                    execute("INSERT INTO homework(title,subject,class_name,teacher_id,description,due_date,created_at) VALUES(?,?,?,?,?,?,?)",
                            (title,subject,class_name,user["id"],description,due.isoformat(),now_str()))
                    st.success("Assignment published.")
                    safe_rerun()
                else:
                    st.error("Complete the required fields.")
    if user["role"] == "student":
        rows = query("SELECT h.*,u.full_name AS teacher FROM homework h JOIN users u ON u.id=h.teacher_id WHERE h.class_name=? ORDER BY due_date",
                     (user["class_name"],))
    else:
        rows = query("SELECT h.*,u.full_name AS teacher FROM homework h JOIN users u ON u.id=h.teacher_id ORDER BY due_date")
    if not rows:
        empty_state("All clear!", "There are no assignments here yet.")
    for h in rows:
        overdue = h["due_date"] < date.today().isoformat()
        color = "#ef767a" if overdue else "#20b8a6"
        status = "Past due" if overdue else "Due " + h["due_date"]
        st.markdown(f"""
        <div class="section-card">
          <div style="display:flex;justify-content:space-between;gap:12px;flex-wrap:wrap">
            <span class="pill">{h['subject']} · {h['class_name']}</span>
            <span style="color:{color};font-weight:700;font-size:.8rem">{status}</span>
          </div>
          <h3 style="margin:12px 0 5px">{h['title']}</h3>
          <p class="muted">{h['description'] or 'No additional instructions.'}</p>
          <small class="muted">Created by {h['teacher']}</small>
        </div>""", unsafe_allow_html=True)


def grades_page(user):
    page_header("Grades", "A clear view of academic performance.")
    if user["role"] == "teacher":
        students = get_students()
        if not students:
            st.info("Create student accounts before adding grades.")
        else:
            with st.expander("＋ Add a grade", expanded=True):
                with st.form("grade_form"):
                    student_map = {f"{s['full_name']} · {s['class_name']}":s["id"] for s in students}
                    selected = st.selectbox("Student", list(student_map.keys()))
                    subject = st.text_input("Subject")
                    grade = st.number_input("Grade", min_value=2.0, max_value=6.0, value=5.0, step=0.25)
                    note = st.text_input("Comment (optional)")
                    grade_date = st.date_input("Date", value=date.today())
                    submitted = st.form_submit_button("Save grade")
                if submitted:
                    if subject:
                        execute("INSERT INTO grades(student_id,teacher_id,subject,grade,note,grade_date) VALUES(?,?,?,?,?,?)",
                                (student_map[selected],user["id"],subject,grade,note,grade_date.isoformat()))
                        st.success("Grade saved.")
                        safe_rerun()
                    else:
                        st.error("Enter a subject.")
        rows = query("""SELECT g.*,s.full_name AS student,s.class_name FROM grades g
                        JOIN users s ON s.id=g.student_id ORDER BY grade_date DESC""")
    else:
        rows = query("SELECT * FROM grades WHERE student_id=? ORDER BY grade_date DESC",(user["id"],))
    if rows:
        data = []
        for r in rows:
            item = {"Subject":r["subject"],"Grade":r["grade"],"Date":r["grade_date"]}
            if user["role"] == "teacher":
                item["Student"] = r["student"]
                item["Class"] = r["class_name"]
            item["Comment"] = r["note"]
            data.append(item)
        st.dataframe(pd.DataFrame(data), use_container_width=True, hide_index=True)
        if user["role"] == "teacher":
            df = pd.DataFrame([dict(r) for r in rows])
            summary = df.groupby("subject",as_index=False)["grade"].mean()
            fig = px.bar(summary,x="subject",y="grade",color="subject",range_y=[0,6],text_auto=".2f")
            fig.update_layout(showlegend=False,height=300,paper_bgcolor="rgba(0,0,0,0)",
                              plot_bgcolor="rgba(0,0,0,0)",font_color="#9aa9c2",xaxis_title="",yaxis_title="Average")
            st.plotly_chart(fig,use_container_width=True)
    else:
        empty_state("No grades recorded", "Grades will appear here when they are added.")


def attendance_page(user):
    page_header("Attendance", "Track classroom presence and attendance history.")
    if user["role"] == "teacher":
        students = get_students()
        if not students:
            st.info("There are no student accounts yet.")
            return
        with st.expander("＋ Record attendance", expanded=True):
            with st.form("attendance_form"):
                student_map = {f"{s['full_name']} · {s['class_name']}":s["id"] for s in students}
                selected = st.selectbox("Student",list(student_map.keys()))
                day = st.date_input("Date",value=date.today())
                subject = st.text_input("Subject / lesson (optional)")
                status = st.selectbox("Status",["Present","Absent","Late","Excused"])
                submitted = st.form_submit_button("Save attendance")
            if submitted:
                sid = student_map[selected]
                conn = db()
                conn.execute("""INSERT INTO attendance(student_id,teacher_id,class_date,status,subject)
                    VALUES(?,?,?,?,?) ON CONFLICT(student_id,class_date,subject)
                    DO UPDATE SET status=excluded.status,teacher_id=excluded.teacher_id""",
                    (sid,user["id"],day.isoformat(),status,subject))
                conn.commit(); conn.close()
                st.success("Attendance saved.")
                safe_rerun()
        rows = query("""SELECT a.*,u.full_name AS student,u.class_name FROM attendance a
                        JOIN users u ON u.id=a.student_id ORDER BY class_date DESC""")
    else:
        rows = query("SELECT * FROM attendance WHERE student_id=? ORDER BY class_date DESC",(user["id"],))
    if rows:
        data=[]
        for r in rows:
            item={"Date":r["class_date"],"Status":r["status"],"Subject":r["subject"]}
            if user["role"]=="teacher":
                item["Student"]=r["student"]; item["Class"]=r["class_name"]
            data.append(item)
        st.dataframe(pd.DataFrame(data),use_container_width=True,hide_index=True)
    else:
        empty_state("No attendance data", "Attendance records will appear here.")


def calendar_page(user):
    page_header("School calendar", "Lessons and assignment deadlines in one timeline.")
    if user["role"] == "student":
        lessons = query("SELECT title,subject,lesson_date AS event_date,'Lesson' AS kind FROM lessons WHERE class_name=?",(user["class_name"],))
        tasks = query("SELECT title,subject,due_date AS event_date,'Homework deadline' AS kind FROM homework WHERE class_name=?",(user["class_name"],))
    else:
        lessons = query("SELECT title,subject,lesson_date AS event_date,'Lesson' AS kind FROM lessons")
        tasks = query("SELECT title,subject,due_date AS event_date,'Homework deadline' AS kind FROM homework")
    items = [dict(x) for x in lessons+tasks]
    if items:
        df=pd.DataFrame(items).sort_values("event_date")
        st.dataframe(df.rename(columns={"title":"Event","subject":"Subject","event_date":"Date","kind":"Type"}),
                     use_container_width=True,hide_index=True)
        fig=px.scatter(df,x="event_date",y="kind",color="kind",hover_name="title",symbol="kind")
        fig.update_layout(height=260,paper_bgcolor="rgba(0,0,0,0)",plot_bgcolor="rgba(0,0,0,0)",
                          font_color="#9aa9c2",xaxis_title="",yaxis_title="")
        st.plotly_chart(fig,use_container_width=True)
    else:
        empty_state("Your calendar is clear", "Lessons and deadlines will appear here when added.")


def announcements_page(user):
    page_header("Announcements", "School news and important updates.")
    if user["role"]=="teacher":
        with st.expander("＋ Publish announcement"):
            with st.form("announcement_form"):
                title=st.text_input("Announcement title")
                body=st.text_area("Message")
                submitted=st.form_submit_button("Publish")
            if submitted:
                if title and body:
                    execute("INSERT INTO announcements(title,body,author_id,created_at) VALUES(?,?,?,?)",
                            (title,body,user["id"],now_str()))
                    st.success("Announcement published.")
                    safe_rerun()
                else:
                    st.error("Enter a title and message.")
    rows=query("""SELECT a.*,u.full_name FROM announcements a JOIN users u ON u.id=a.author_id
                  ORDER BY a.id DESC""")
    if rows:
        for a in rows:
            st.markdown(f"""
            <div class="section-card">
              <span class="pill">SCHOOL UPDATE</span>
              <h3 style="margin:10px 0 4px">{a['title']}</h3>
              <p>{a['body']}</p>
              <small class="muted">{a['full_name']} · {a['created_at'][:16]}</small>
            </div>""",unsafe_allow_html=True)
    else:
        empty_state("No announcements yet","School announcements will show up here.")


def ai_assistant_page(user):
    page_header("AI learning assistant", "Ask questions, explore ideas and get help understanding topics.")
    st.markdown("""
    <div class="section-card">
      <span class="live-dot"></span><b>AI assistant</b>
      <p class="muted" style="margin:8px 0 0">Powered by Groq AI. Ask questions, get clear explanations, plan lessons and create practice questions.</p>
    </div>""",unsafe_allow_html=True)
    history=query("SELECT role,content FROM chat_messages WHERE user_id=? ORDER BY id DESC LIMIT 30",(user["id"],))
    for msg in reversed(history):
        with st.chat_message("assistant" if msg["role"]=="assistant" else "user"):
            st.markdown(msg["content"])
    prompt=st.chat_input("Ask something about a subject, lesson or study plan...")
    if prompt:
        execute("INSERT INTO chat_messages(user_id,role,content,created_at) VALUES(?,?,?,?)",
                (user["id"],"user",prompt,now_str()))
        client=get_groq_client()
        if client:
            with st.spinner("Thinking..."):
                try:
                    recent=query("SELECT role,content FROM chat_messages WHERE user_id=? ORDER BY id DESC LIMIT 12",(user["id"],))
                    messages=[{"role":"system","content":(
                        "You are NEXUS, a friendly and careful school learning assistant. "
                        "Explain clearly at a school-appropriate level. Encourage learning rather than simply doing all work. "
                        f"The current user is a {user['role']}. Their class is {user['class_name'] or 'not specified'}. "
                        "Do not claim access to private school records unless provided in the conversation."
                    )}]
                    for m in reversed(recent):
                        messages.append({"role":m["role"],"content":m["content"]})
                    response=client.chat.completions.create(
                        model=get_groq_model(),
                        messages=messages,
                        temperature=0.6,
                    )
                    answer=response.choices[0].message.content or "I couldn't generate a response. Please try again."
                except Exception as e:
                    answer="Groq could not complete the request. Check your GROQ_API_KEY, model availability and network connection. Details: "+str(e)[:250]
        else:
            answer=("The AI assistant is ready, but no Groq API key is configured. "
                    "Add GROQ_API_KEY to Streamlit Cloud → App → Settings → Secrets, or to your local .env file. "
                    "Create a key at https://console.groq.com/keys, save it, and restart the app.")
        execute("INSERT INTO chat_messages(user_id,role,content,created_at) VALUES(?,?,?,?)",
                (user["id"],"assistant",answer,now_str()))
        safe_rerun()
    if st.button("Clear my chat history"):
        execute("DELETE FROM chat_messages WHERE user_id=?",(user["id"],))
        safe_rerun()


def analytics_page(user):
    page_header("Analytics", "Understand progress with live school data.")
    if user["role"]=="teacher":
        grades=query("SELECT subject,grade FROM grades")
        if grades:
            df=pd.DataFrame([dict(g) for g in grades])
            c1,c2=st.columns(2)
            with c1:
                fig=px.histogram(df,x="grade",nbins=9,title="Grade distribution")
                fig.update_layout(height=300,paper_bgcolor="rgba(0,0,0,0)",plot_bgcolor="rgba(0,0,0,0)",font_color="#9aa9c2")
                st.plotly_chart(fig,use_container_width=True)
            with c2:
                subject=df.groupby("subject",as_index=False)["grade"].mean()
                fig=px.pie(subject,names="subject",values="grade",hole=.58,title="Average by subject")
                fig.update_layout(height=300,paper_bgcolor="rgba(0,0,0,0)",font_color="#9aa9c2")
                st.plotly_chart(fig,use_container_width=True)
        else:
            empty_state("Analytics will appear here","Add grades to unlock performance charts.")
        all_users=query("SELECT role,COUNT(*) AS total FROM users GROUP BY role")
        if all_users:
            st.markdown("### Platform overview")
            st.dataframe(pd.DataFrame([dict(x) for x in all_users]),use_container_width=True,hide_index=True)
    else:
        grades=query("SELECT subject,grade,grade_date FROM grades WHERE student_id=?",(user["id"],))
        if grades:
            df=pd.DataFrame([dict(g) for g in grades])
            fig=px.bar(df,x="grade_date",y="grade",color="subject",barmode="group",range_y=[0,6])
            fig.update_layout(height=320,paper_bgcolor="rgba(0,0,0,0)",plot_bgcolor="rgba(0,0,0,0)",font_color="#9aa9c2")
            st.plotly_chart(fig,use_container_width=True)
        else:
            empty_state("Your analytics are waiting","Your personal charts will appear when grades are recorded.")


def settings_page(user):
    page_header("Settings", "Personalize your NEXUS experience.")
    st.markdown("### Appearance")
    current=st.session_state.get("theme","Dark")
    theme=st.radio("Choose theme",["Dark","Light"],index=0 if current=="Dark" else 1,horizontal=True)
    if theme!=current:
        st.session_state.theme=theme
        safe_rerun()
    st.markdown("### Profile")
    with st.form("profile_form"):
        name=st.text_input("Full name",value=user["full_name"])
        email=st.text_input("Email",value=user["email"])
        class_name=st.text_input("Class / group",value=user["class_name"] or "")
        submitted=st.form_submit_button("Save profile")
    if submitted:
        other=user_by_email(email)
        if other and other["id"]!=user["id"]:
            st.error("That email is already in use.")
        elif name.strip() and email.strip():
            execute("UPDATE users SET full_name=?,email=?,class_name=? WHERE id=?",
                    (name.strip(),email.strip().lower(),class_name.strip(),user["id"]))
            st.success("Profile updated.")
            safe_rerun()
        else:
            st.error("Name and email cannot be empty.")
    st.markdown("### Security")
    with st.form("password_form"):
        old=st.text_input("Current password",type="password")
        new=st.text_input("New password",type="password")
        confirm=st.text_input("Confirm new password",type="password")
        change=st.form_submit_button("Change password")
    if change:
        fresh=query("SELECT password_hash FROM users WHERE id=?",(user["id"],),one=True)
        if not verify_password(old,fresh["password_hash"]):
            st.error("Current password is incorrect.")
        elif len(new)<8:
            st.error("New password must contain at least 8 characters.")
        elif new!=confirm:
            st.error("Passwords do not match.")
        else:
            execute("UPDATE users SET password_hash=? WHERE id=?",(hash_password(new),user["id"]))
            st.success("Password changed successfully.")


# ----------------------------- APP ROUTER -----------------------------

def main():
    if "theme" not in st.session_state:
        st.session_state.theme="Dark"
    inject_css(st.session_state.theme)

    if "user_id" not in st.session_state:
        auth_screen()
        return

    user=query("SELECT * FROM users WHERE id=?",(st.session_state.user_id,),one=True)
    if not user:
        logout()
        return

    pages=[
        ("Dashboard","⌂"),
        ("Lessons","▤"),
        ("Homework","✎"),
        ("Grades","★"),
        ("Attendance","✓"),
        ("Calendar","▦"),
        ("Announcements","◈"),
        ("AI Assistant","✧"),
        ("Analytics","▥"),
        ("Settings","⚙"),
    ]
    if user["role"]=="teacher":
        pages.insert(1,("Students","♙"))

    with st.sidebar:
        st.markdown(f"""
        <div class="brand-mark"><div class="brand-icon">N</div><div>NEXUS<br>
        <span style="font-size:.65rem;color:var(--muted);font-weight:600;letter-spacing:.13em">SCHOOL PLATFORM</span></div></div>
        """,unsafe_allow_html=True)
        st.write("")
        st.markdown(f"<div class='welcome-small'>Signed in as</div><b>{user['full_name']}</b>",unsafe_allow_html=True)
        st.caption("Teacher account" if user["role"]=="teacher" else f"Student · {user['class_name'] or 'No class set'}")
        st.divider()
        labels=[f"{icon}  {name}" for name,icon in pages]
        current=st.session_state.get("page","Dashboard")
        current_index=next((i for i,p in enumerate(pages) if p[0]==current),0)
        selected=st.radio("NAVIGATION",labels,index=current_index,label_visibility="collapsed")
        st.session_state.page=pages[labels.index(selected)][0]
        st.divider()
        st.markdown(f"<span class='live-dot'></span><span class='welcome-small'>All systems ready</span>",unsafe_allow_html=True)
        if st.button("↗  Sign out",use_container_width=True):
            logout()
        st.caption("NEXUS v2.0 · Built for learning")

    page=st.session_state.page
    if page=="Dashboard":
        teacher_dashboard(user) if user["role"]=="teacher" else student_dashboard(user)
    elif page=="Students": students_page(user)
    elif page=="Lessons": lessons_page(user)
    elif page=="Homework": homework_page(user)
    elif page=="Grades": grades_page(user)
    elif page=="Attendance": attendance_page(user)
    elif page=="Calendar": calendar_page(user)
    elif page=="Announcements": announcements_page(user)
    elif page=="AI Assistant": ai_assistant_page(user)
    elif page=="Analytics": analytics_page(user)
    elif page=="Settings": settings_page(user)

    st.markdown("<div style='height:20px'></div>",unsafe_allow_html=True)
    st.caption("NEXUS School Management · Keep learning, keep growing.")


if __name__ == "__main__":
    main()
