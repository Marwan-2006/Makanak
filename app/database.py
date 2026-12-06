"""SQLite database: tables (same design as database/schema.sql) and demo data."""
import os
import sqlite3

from security import hash_password

DB_PATH = os.environ.get("MAKANAK_DB", os.path.join(os.path.dirname(os.path.abspath(__file__)), "makanak.db"))

# Same tables, columns and CHECK rules as the PostgreSQL design.
# SQLite has no EXCLUDE constraint, so the "no overlapping bookings" rule (D5)
# is enforced in services.book_space() inside one locked transaction.
SCHEMA = """
CREATE TABLE IF NOT EXISTS campuses (
    campus_id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL UNIQUE,
    city TEXT NOT NULL,
    address TEXT
);
CREATE TABLE IF NOT EXISTS users (
    user_id INTEGER PRIMARY KEY AUTOINCREMENT,
    university_id TEXT NOT NULL UNIQUE,
    full_name TEXT NOT NULL,
    email TEXT NOT NULL UNIQUE,
    password_hash TEXT NOT NULL,
    role TEXT NOT NULL CHECK (role IN ('STUDENT','STAFF','ADMIN')),
    is_active INTEGER NOT NULL DEFAULT 1,
    created_at TEXT NOT NULL DEFAULT (datetime('now','localtime'))
);
CREATE TABLE IF NOT EXISTS students (
    user_id INTEGER PRIMARY KEY REFERENCES users(user_id) ON DELETE CASCADE,
    faculty TEXT NOT NULL,
    academic_year INTEGER NOT NULL CHECK (academic_year BETWEEN 1 AND 7)
);
CREATE TABLE IF NOT EXISTS staff (
    user_id INTEGER PRIMARY KEY REFERENCES users(user_id) ON DELETE CASCADE,
    department TEXT NOT NULL,
    job_title TEXT
);
CREATE TABLE IF NOT EXISTS spaces (
    space_id INTEGER PRIMARY KEY AUTOINCREMENT,
    campus_id INTEGER NOT NULL REFERENCES campuses(campus_id),
    managed_by INTEGER NOT NULL REFERENCES staff(user_id),
    name TEXT NOT NULL,
    space_type TEXT NOT NULL CHECK (space_type IN
        ('STUDY_ROOM','MEETING_ROOM','COMPUTER_LAB','ACTIVITY_ROOM','HALL')),
    building TEXT NOT NULL,
    floor_number INTEGER NOT NULL DEFAULT 0,
    capacity INTEGER NOT NULL CHECK (capacity > 0),
    facilities TEXT,
    approval_mode TEXT NOT NULL DEFAULT 'AUTO' CHECK (approval_mode IN ('AUTO','REQUIRES_APPROVAL')),
    is_active INTEGER NOT NULL DEFAULT 1,
    UNIQUE (campus_id, building, name)
);
CREATE TABLE IF NOT EXISTS time_slots (
    slot_id INTEGER PRIMARY KEY AUTOINCREMENT,
    space_id INTEGER NOT NULL REFERENCES spaces(space_id) ON DELETE CASCADE,
    day_of_week TEXT NOT NULL CHECK (day_of_week IN
        ('MONDAY','TUESDAY','WEDNESDAY','THURSDAY','FRIDAY','SATURDAY','SUNDAY')),
    open_time TEXT NOT NULL,
    close_time TEXT NOT NULL,
    CHECK (open_time < close_time),
    UNIQUE (space_id, day_of_week, open_time)
);
CREATE TABLE IF NOT EXISTS bookings (
    booking_id INTEGER PRIMARY KEY AUTOINCREMENT,
    student_id INTEGER NOT NULL REFERENCES students(user_id),
    space_id INTEGER NOT NULL REFERENCES spaces(space_id),
    decided_by INTEGER REFERENCES staff(user_id),
    start_datetime TEXT NOT NULL,
    end_datetime TEXT NOT NULL,
    purpose TEXT NOT NULL,
    attendees_count INTEGER NOT NULL CHECK (attendees_count > 0),
    status TEXT NOT NULL CHECK (status IN ('PENDING','CONFIRMED','REJECTED','CANCELLED')),
    created_at TEXT NOT NULL DEFAULT (datetime('now','localtime')),
    decided_at TEXT,
    cancelled_at TEXT,
    status_reason TEXT,
    CHECK (end_datetime > start_datetime),
    CHECK (status <> 'REJECTED' OR (decided_by IS NOT NULL AND status_reason IS NOT NULL)),
    CHECK (status <> 'CANCELLED' OR cancelled_at IS NOT NULL)
);
CREATE TABLE IF NOT EXISTS notifications (
    notification_id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL REFERENCES users(user_id) ON DELETE CASCADE,
    booking_id INTEGER REFERENCES bookings(booking_id) ON DELETE SET NULL,
    message TEXT NOT NULL,
    is_read INTEGER NOT NULL DEFAULT 0,
    created_at TEXT NOT NULL DEFAULT (datetime('now','localtime'))
);
CREATE TABLE IF NOT EXISTS activity_logs (
    log_id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER REFERENCES users(user_id) ON DELETE SET NULL,
    action TEXT NOT NULL,
    entity_type TEXT NOT NULL,
    entity_id INTEGER,
    details TEXT,
    created_at TEXT NOT NULL DEFAULT (datetime('now','localtime'))
);
CREATE TABLE IF NOT EXISTS system_settings (
    setting_key TEXT PRIMARY KEY,
    setting_value TEXT NOT NULL,
    description TEXT,
    updated_by INTEGER REFERENCES users(user_id) ON DELETE SET NULL,
    updated_at TEXT NOT NULL DEFAULT (datetime('now','localtime'))
);
"""


def get_connection():
    # isolation_level=None -> we control transactions ourselves (see services.transaction)
    conn = sqlite3.connect(DB_PATH, isolation_level=None)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def init_db(conn):
    """Create the tables and, on the very first run, add demo data."""
    conn.executescript(SCHEMA)
    if conn.execute("SELECT COUNT(*) FROM users").fetchone()[0] == 0:
        seed_demo_data(conn)


def seed_demo_data(conn):
    conn.execute("INSERT INTO campuses (name, city, address) VALUES ('Main Campus', 'Cairo', 'University Street')")

    def add_user(uid, name, email, password, role):
        cur = conn.execute(
            "INSERT INTO users (university_id, full_name, email, password_hash, role) VALUES (?,?,?,?,?)",
            (uid, name, email, hash_password(password), role))
        return cur.lastrowid

    add_user("A0001", "System Administrator", "admin@university.edu", "admin123", "ADMIN")

    mona = add_user("S1001", "Mona Hassan", "mona@university.edu", "staff123", "STAFF")
    karim = add_user("S1002", "Karim Adel", "karim@university.edu", "staff123", "STAFF")
    conn.execute("INSERT INTO staff VALUES (?,?,?)", (mona, "Computer Science", "Lab Supervisor"))
    conn.execute("INSERT INTO staff VALUES (?,?,?)", (karim, "Student Activities", "Activities Officer"))

    ahmed = add_user("20240001", "Ahmed Samir", "ahmed@student.edu", "student123", "STUDENT")
    nour = add_user("20240002", "Nour Khaled", "nour@student.edu", "student123", "STUDENT")
    conn.execute("INSERT INTO students VALUES (?,?,?)", (ahmed, "Engineering", 3))
    conn.execute("INSERT INTO students VALUES (?,?,?)", (nour, "Computer Science", 2))

    spaces = [
        ("Study Room 101", "STUDY_ROOM", "Library", 1, 6, "Whiteboard, power sockets", "AUTO", mona),
        ("Meeting Room 2", "MEETING_ROOM", "Student Union", 0, 10, "Projector, whiteboard", "AUTO", karim),
        ("Computer Lab 3", "COMPUTER_LAB", "Engineering Building", 2, 30, "30 PCs, projector", "REQUIRES_APPROVAL", mona),
        ("Main Hall", "HALL", "Administration Building", 0, 200, "Stage, sound system", "REQUIRES_APPROVAL", karim),
        ("Activity Room A", "ACTIVITY_ROOM", "Student Union", 1, 25, "Tables, chairs", "AUTO", karim),
    ]
    working_days = ["SATURDAY", "SUNDAY", "MONDAY", "TUESDAY", "WEDNESDAY", "THURSDAY"]
    for name, stype, building, floor, cap, facilities, mode, manager in spaces:
        cur = conn.execute(
            """INSERT INTO spaces (campus_id, managed_by, name, space_type, building, floor_number,
                                   capacity, facilities, approval_mode) VALUES (1,?,?,?,?,?,?,?,?)""",
            (manager, name, stype, building, floor, cap, facilities, mode))
        for day in working_days:
            conn.execute("INSERT INTO time_slots (space_id, day_of_week, open_time, close_time) VALUES (?,?,?,?)",
                         (cur.lastrowid, day, "08:00", "20:00"))

    # Default booking rules (decision D6)
    for key, value, text in [
        ("MAX_BOOKING_HOURS", "3", "Maximum duration of one booking, in hours"),
        ("ADVANCE_DAYS", "14", "How many days ahead a booking may be made"),
        ("MAX_ACTIVE_BOOKINGS", "3", "Maximum PENDING/CONFIRMED future bookings per student"),
        ("CANCEL_DEADLINE_HOURS", "2", "Latest cancellation time before booking start, in hours"),
    ]:
        conn.execute("INSERT INTO system_settings (setting_key, setting_value, description) VALUES (?,?,?)",
                     (key, value, text))
