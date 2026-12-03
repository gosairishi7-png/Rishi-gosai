
import streamlit as st
import sqlite3
from pathlib import Path
from datetime import date, datetime
import pandas as pd

# -------------------- CONFIG --------------------
st.set_page_config(
    page_title="CampusSphere | College Events",
    page_icon="🎓",
    layout="wide",
    initial_sidebar_state="expanded",
)

BASE_DIR = Path(__file__).parent
DB_FILE = BASE_DIR / "campus_events.db"

# -------------------- DATABASE --------------------
def get_db():
    conn = sqlite3.connect(DB_FILE, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_db()
    cur = conn.cursor()

    cur.execute("""
        CREATE TABLE IF NOT EXISTS events (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            category TEXT NOT NULL,
            event_date TEXT NOT NULL,
            event_time TEXT NOT NULL,
            venue TEXT NOT NULL,
            organizer TEXT NOT NULL,
            description TEXT NOT NULL,
            capacity INTEGER NOT NULL
        )
    """)

    cur.execute("""
        CREATE TABLE IF NOT EXISTS registrations (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            event_id INTEGER NOT NULL,
            student_name TEXT NOT NULL,
            email TEXT NOT NULL,
            department TEXT NOT NULL,
            year TEXT NOT NULL,
            phone TEXT NOT NULL,
            registered_at TEXT NOT NULL,
            UNIQUE(event_id, email),
            FOREIGN KEY(event_id) REFERENCES events(id)
        )
    """)

    count = cur.execute("SELECT COUNT(*) FROM events").fetchone()[0]
    if count == 0:
        demo_events = [
            (
                "TechNova 2026", "Technology", "2026-12-12", "10:00 AM",
                "Main Auditorium", "Department of Computer Science",
                "A technology festival featuring coding challenges, project demonstrations, AI sessions and expert talks.", 250
            ),
            (
                "Campus Cultural Carnival", "Cultural", "2026-12-18", "04:00 PM",
                "Open Air Theatre", "Student Cultural Club",
                "A vibrant celebration of music, dance, theatre, art and student creativity.", 500
            ),
            (
                "Inter-College Sports Meet", "Sports", "2027-01-08", "08:00 AM",
                "College Sports Ground", "Physical Education Department",
                "Annual athletics and team-sport competition with participating colleges.", 300
            ),
            (
                "Career & Internship Fair", "Career", "2027-01-20", "09:30 AM",
                "Seminar Hall", "Training & Placement Cell",
                "Connect with recruiters, discover internships and attend career guidance sessions.", 400
            ),
            (
                "Innovation & Project Expo", "Workshop", "2027-02-05", "10:30 AM",
                "Innovation Centre", "Innovation Club",
                "Showcase student projects, prototypes and practical solutions to real-world problems.", 180
            ),
        ]
        cur.executemany("""
            INSERT INTO events
            (title, category, event_date, event_time, venue, organizer, description, capacity)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """, demo_events)

    conn.commit()
    conn.close()

def all_events(category="All", search=""):
    conn = get_db()
    sql = "SELECT * FROM events WHERE 1=1"
    params = []
    if category != "All":
        sql += " AND category=?"
        params.append(category)
    if search.strip():
        sql += " AND (title LIKE ? OR venue LIKE ? OR organizer LIKE ?)"
        q = f"%{search.strip()}%"
        params.extend([q, q, q])
    sql += " ORDER BY event_date ASC, event_time ASC"
    rows = conn.execute(sql, params).fetchall()
    conn.close()
    return [dict(r) for r in rows]

def registration_count(event_id):
    conn = get_db()
    n = conn.execute(
        "SELECT COUNT(*) FROM registrations WHERE event_id=?",
        (event_id,)
    ).fetchone()[0]
    conn.close()
    return n

def register_student(event_id, name, email, department, year, phone):
    conn = get_db()
    try:
        conn.execute("""
            INSERT INTO registrations
            (event_id, student_name, email, department, year, phone, registered_at)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """, (
            event_id, name, email.lower(), department, year, phone,
            datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        ))
        conn.commit()
        return True, "Registration completed successfully."
    except sqlite3.IntegrityError:
        return False, "This email is already registered for this event."
    finally:
        conn.close()

def create_event(title, category, event_date, event_time, venue, organizer, description, capacity):
    conn = get_db()
    conn.execute("""
        INSERT INTO events
        (title, category, event_date, event_time, venue, organizer, description, capacity)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
    """, (
        title, category, event_date.isoformat(), event_time,
        venue, organizer, description, capacity
    ))
    conn.commit()
    conn.close()

def registration_dataframe():
    conn = get_db()
    df = pd.read_sql_query("""
        SELECT
            r.id AS ID,
            e.title AS Event,
            r.student_name AS Student,
            r.email AS Email,
            r.department AS Department,
            r.year AS Year,
            r.phone AS Phone,
            r.registered_at AS "Registered At"
        FROM registrations r
        INNER JOIN events e ON e.id = r.event_id
        ORDER BY r.registered_at DESC
    """, conn)
    conn.close()
    return df

init_db()

# -------------------- STYLING --------------------
st.markdown("""
<style>
    .stApp {
        background: #f7f9fc;
    }
    [data-testid="stSidebar"] {
        background: #111827;
    }
    [data-testid="stSidebar"] * {
        color: #f9fafb !important;
    }
    .hero {
        padding: 42px 44px;
        border-radius: 26px;
        background: linear-gradient(135deg, #111827 0%, #1e3a8a 55%, #4f46e5 100%);
        color: white;
        box-shadow: 0 12px 30px rgba(30,58,138,.18);
        margin-bottom: 28px;
    }
    .hero h1 {
        font-size: 3.3rem;
        margin: 5px 0;
        font-weight: 800;
    }
    .hero p {
        font-size: 1.08rem;
        max-width: 760px;
        opacity: .92;
    }
    .eyebrow {
        font-size: .78rem;
        font-weight: 800;
        letter-spacing: .16em;
        text-transform: uppercase;
        opacity: .85;
    }
    .section-title {
        font-size: 1.7rem;
        font-weight: 800;
        margin-top: 8px;
    }
    .event-card {
        background: white;
        border: 1px solid #e5e7eb;
        border-radius: 20px;
        padding: 20px;
        margin-bottom: 16px;
        box-shadow: 0 6px 20px rgba(15,23,42,.05);
    }
    .event-title {
        font-size: 1.25rem;
        font-weight: 800;
        color: #111827;
    }
    .event-meta {
        color: #4b5563;
        font-size: .92rem;
        margin-top: 7px;
    }
    .tag {
        display: inline-block;
        background: #eef2ff;
        color: #3730a3;
        padding: 5px 10px;
        border-radius: 999px;
        font-size: .75rem;
        font-weight: 800;
    }
    .feature {
        background: white;
        border: 1px solid #e5e7eb;
        border-radius: 18px;
        padding: 22px;
        height: 100%;
        box-shadow: 0 5px 18px rgba(15,23,42,.04);
    }
    .feature h3 {
        margin-top: 5px;
    }
    .footer {
        text-align: center;
        color: #6b7280;
        padding: 35px 0 10px;
        font-size: .85rem;
    }
</style>
""", unsafe_allow_html=True)

# -------------------- SIDEBAR --------------------
with st.sidebar:
    st.markdown("## 🎓 CampusSphere")
    st.caption("College Event Management System")
    st.divider()

    page = st.radio(
        "MAIN MENU",
        ["🏠 Home", "📅 Events", "📝 Register", "📊 Admin Dashboard", "ℹ️ About"],
    )

    st.divider()
    st.markdown("### Project")
    st.caption("Assignment #2")
    st.caption("GitHub + Streamlit Deployment")

# -------------------- HOME --------------------
if page == "🏠 Home":
    st.markdown("""
    <div class="hero">
        <div class="eyebrow">COLLEGE EVENT MANAGEMENT</div>
        <h1>CampusSphere</h1>
        <p>
            Discover campus events, reserve your seat, and connect with
            student communities through one simple digital platform.
        </p>
    </div>
    """, unsafe_allow_html=True)

    events = all_events()
    total_events = len(events)
    total_registrations = sum(registration_count(e["id"]) for e in events)

    m1, m2, m3 = st.columns(3)
    m1.metric("Upcoming Events", total_events)
    m2.metric("Student Registrations", total_registrations)
    m3.metric("Event Categories", len(set(e["category"] for e in events)))

    st.markdown('<div class="section-title">Why CampusSphere?</div>', unsafe_allow_html=True)
    f1, f2, f3 = st.columns(3)

    with f1:
        st.markdown("""
        <div class="feature">
        <h3>📅 Discover Events</h3>
        <p>Find technical, cultural, sports, career and workshop events in one place.</p>
        </div>
        """, unsafe_allow_html=True)

    with f2:
        st.markdown("""
        <div class="feature">
        <h3>📝 Register Online</h3>
        <p>Students can register quickly using a simple online registration form.</p>
        </div>
        """, unsafe_allow_html=True)

    with f3:
        st.markdown("""
        <div class="feature">
        <h3>📊 Manage Easily</h3>
        <p>Organizers can create events and monitor registrations from the dashboard.</p>
        </div>
        """, unsafe_allow_html=True)

    st.markdown("### ⭐ Featured Events")
    for e in events[:3]:
        used = registration_count(e["id"])
        remaining = max(0, e["capacity"] - used)
        with st.container(border=True):
            c1, c2 = st.columns([4, 1])
            with c1:
                st.markdown(f"**{e['title']}**")
                st.caption(f"{e['category']} • {e['event_date']} • {e['event_time']} • {e['venue']}")
                st.write(e["description"])
            with c2:
                st.metric("Seats left", remaining)
                if remaining > 0 and st.button("Register", key=f"home_{e['id']}"):
                    st.session_state["selected_event"] = e["id"]
                    st.session_state["goto_register"] = True
                    st.rerun()

# -------------------- EVENTS --------------------
elif page == "📅 Events":
    st.title("📅 Explore College Events")
    st.write("Browse upcoming activities and find the right event for you.")

    c1, c2 = st.columns([1, 2])
    categories = ["All"] + sorted({e["category"] for e in all_events()})
    with c1:
        category = st.selectbox("Category", categories)
    with c2:
        search = st.text_input("Search", placeholder="Search event, venue or organizer...")

    events = all_events(category, search)

    if not events:
        st.info("No events match your search.")
    else:
        for e in events:
            used = registration_count(e["id"])
            remaining = max(0, e["capacity"] - used)
            with st.container(border=True):
                c1, c2 = st.columns([4, 1])
                with c1:
                    st.markdown(f"### {e['title']}")
                    st.markdown(f'<span class="tag">{e["category"]}</span>', unsafe_allow_html=True)
                    st.markdown(
                        f'<div class="event-meta">📅 {e["event_date"]} &nbsp; • &nbsp; '
                        f'🕒 {e["event_time"]} &nbsp; • &nbsp; 📍 {e["venue"]}</div>',
                        unsafe_allow_html=True
                    )
                    st.write(e["description"])
                    st.caption(f"Organizer: {e['organizer']}")
                with c2:
                    st.metric("Seats left", remaining)
                    if remaining > 0:
                        if st.button("Register", key=f"events_{e['id']}"):
                            st.session_state["selected_event"] = e["id"]
                            st.session_state["goto_register"] = True
                            st.rerun()
                    else:
                        st.error("Full")

# -------------------- REGISTER --------------------
elif page == "📝 Register":
    st.title("📝 Student Registration")
    events = all_events()

    if not events:
        st.warning("No events are currently available.")
    else:
        labels = [f"{e['title']} — {e['event_date']}" for e in events]
        selected_id = st.session_state.get("selected_event", events[0]["id"])
        idx = next((i for i, e in enumerate(events) if e["id"] == selected_id), 0)

        choice = st.selectbox("Select Event", labels, index=idx)
        event = events[labels.index(choice)]
        remaining = max(0, event["capacity"] - registration_count(event["id"]))

        st.info(
            f"**{event['title']}**  |  📅 {event['event_date']}  |  "
            f"📍 {event['venue']}  |  🎟️ {remaining} seats remaining"
        )

        if remaining == 0:
            st.error("Registration for this event is closed.")
        else:
            with st.form("student_registration"):
                c1, c2 = st.columns(2)
                with c1:
                    name = st.text_input("Full Name *")
                    email = st.text_input("College Email *")
                    department = st.text_input("Department *")
                with c2:
                    phone = st.text_input("Phone Number *")
                    year = st.selectbox("Year *", ["1st Year", "2nd Year", "3rd Year", "4th Year", "Postgraduate"])
                    st.write("")
                    st.caption("Fields marked * are required.")

                submitted = st.form_submit_button("Confirm Registration", type="primary")

                if submitted:
                    if not all([name.strip(), email.strip(), department.strip(), phone.strip()]):
                        st.error("Please complete all required fields.")
                    elif "@" not in email or "." not in email:
                        st.error("Please enter a valid email address.")
                    elif len(phone.strip()) < 10:
                        st.error("Please enter a valid phone number.")
                    else:
                        ok, msg = register_student(
                            event["id"], name.strip(), email.strip(),
                            department.strip(), year, phone.strip()
                        )
                        if ok:
                            st.success("🎉 " + msg)
                            st.balloons()
                        else:
                            st.warning(msg)

# -------------------- ADMIN --------------------
elif page == "📊 Admin Dashboard":
    st.title("📊 Admin Dashboard")
    st.caption("Event organizer panel for the mini project demonstration.")

    tab1, tab2, tab3 = st.tabs(["➕ Create Event", "👥 Registrations", "📈 Analytics"])

    with tab1:
        with st.form("create_event"):
            c1, c2 = st.columns(2)
            with c1:
                title = st.text_input("Event Title *")
                category = st.selectbox("Category", ["Technology", "Cultural", "Sports", "Career", "Workshop", "Other"])
                event_date = st.date_input("Event Date", min_value=date.today())
                event_time = st.text_input("Event Time", "10:00 AM")
            with c2:
                venue = st.text_input("Venue *")
                organizer = st.text_input("Organizer / Department *")
                capacity = st.number_input("Maximum Capacity", min_value=1, max_value=5000, value=100, step=10)

            description = st.text_area("Event Description *", height=120)
            submit = st.form_submit_button("Create Event", type="primary")

            if submit:
                if not all([title.strip(), venue.strip(), organizer.strip(), description.strip()]):
                    st.error("Please complete all required fields.")
                else:
                    create_event(
                        title.strip(), category, event_date,
                        event_time.strip(), venue.strip(),
                        organizer.strip(), description.strip(),
                        int(capacity)
                    )
                    st.success("Event created successfully.")
                    st.rerun()

    with tab2:
        df = registration_dataframe()
        if df.empty:
            st.info("No registrations yet.")
        else:
            st.dataframe(df, use_container_width=True, hide_index=True)
            csv = df.to_csv(index=False).encode("utf-8")
            st.download_button(
                "⬇️ Download Registration CSV",
                data=csv,
                file_name="campussphere_registrations.csv",
                mime="text/csv"
            )

    with tab3:
        events = all_events()
        df = registration_dataframe()

        a, b, c = st.columns(3)
        a.metric("Events", len(events))
        b.metric("Registrations", len(df))
        c.metric("Available Seats", sum(max(0, e["capacity"] - registration_count(e["id"])) for e in events))

        if events:
            chart_data = pd.DataFrame([
                {
                    "Event": e["title"],
                    "Registrations": registration_count(e["id"])
                }
                for e in events
            ])
            st.bar_chart(chart_data.set_index("Event"))

# -------------------- ABOUT --------------------
elif page == "ℹ️ About":
    st.title("ℹ️ About CampusSphere")
    st.write("""
    CampusSphere is a college event management system created as a mini-project.
    It provides a central platform for students to discover events and register online,
    while organizers can create events and manage registration information.
    """)

    st.subheader("Technology Stack")
    st.markdown("""
    - **Programming Language:** Python
    - **Web Framework:** Streamlit
    - **Database:** SQLite
    - **Data Processing:** Pandas
    - **Version Control:** GitHub
    - **Cloud Deployment:** Streamlit Community Cloud
    """)

    st.subheader("Project Modules")
    st.markdown("""
    1. Home Dashboard
    2. Event Management
    3. Student Registration
    4. Admin Dashboard
    5. Registration Analytics
    6. CSV Data Export
    """)

st.markdown("""
<div class="footer">
    CampusSphere • College Event Management System • Assignment #2
</div>
""", unsafe_allow_html=True)
