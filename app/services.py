"""Business logic of Makanak.

Every function receives an open SQLite connection. Rule violations raise MakanakError
with a message that is shown to the user.
"""
from contextlib import contextmanager
from datetime import datetime, timedelta

from security import hash_password, verify_password

DAY_NAMES = ["MONDAY", "TUESDAY", "WEDNESDAY", "THURSDAY", "FRIDAY", "SATURDAY", "SUNDAY"]
SPACE_TYPES = ["STUDY_ROOM", "MEETING_ROOM", "COMPUTER_LAB", "ACTIVITY_ROOM", "HALL"]
APPROVAL_MODES = ["AUTO", "REQUIRES_APPROVAL"]
DT_FORMAT = "%Y-%m-%d %H:%M"


class MakanakError(Exception):
    """A business-rule problem that should be explained to the user."""


# ---------------------------------------------------------------- helpers
@contextmanager
def transaction(conn):
    """BEGIN IMMEDIATE locks the database for writing, so two bookings cannot race."""
    conn.execute("BEGIN IMMEDIATE")
    try:
        yield
        conn.execute("COMMIT")
    except Exception:
        conn.execute("ROLLBACK")
        raise


def now_text():
    return datetime.now().strftime(DT_FORMAT)


def parse_datetime(text):
    try:
        return datetime.strptime(text.strip(), DT_FORMAT)
    except ValueError:
        raise MakanakError("Use the format YYYY-MM-DD HH:MM, for example 2026-12-20 10:30.")


def parse_date(text):
    try:
        return datetime.strptime(text.strip(), "%Y-%m-%d")
    except ValueError:
        raise MakanakError("Use the date format YYYY-MM-DD, for example 2026-12-20.")


def parse_time(text):
    try:
        return datetime.strptime(text.strip(), "%H:%M").strftime("%H:%M")
    except ValueError:
        raise MakanakError("Use the time format HH:MM, for example 14:30.")


def parse_positive_int(text, what):
    try:
        value = int(str(text).strip())
    except ValueError:
        raise MakanakError(f"{what} must be a whole number.")
    if value <= 0:
        raise MakanakError(f"{what} must be greater than zero.")
    return value


def get_rules(conn):
    rows = conn.execute("SELECT setting_key, setting_value FROM system_settings").fetchall()
    return {r["setting_key"]: int(r["setting_value"]) for r in rows}


def log_action(conn, user_id, action, entity_type, entity_id=None, details=None):
    conn.execute(
        "INSERT INTO activity_logs (user_id, action, entity_type, entity_id, details) VALUES (?,?,?,?,?)",
        (user_id, action, entity_type, entity_id, details))


def notify(conn, user_id, message, booking_id=None):
    conn.execute("INSERT INTO notifications (user_id, booking_id, message) VALUES (?,?,?)",
                 (user_id, booking_id, message))


def check_window(start, end, rules):
    """Interval must be in the future and inside the advance-booking window."""
    if end <= start:
        raise MakanakError("The end time must be after the start time.")
    now = datetime.now()
    if start <= now:
        raise MakanakError("The start time must be in the future.")
    if start > now + timedelta(days=rules["ADVANCE_DAYS"]):
        raise MakanakError(f"You can only book up to {rules['ADVANCE_DAYS']} days ahead.")


# ---------------------------------------------------------------- authentication (FR-01)
def login(conn, university_id, password):
    row = conn.execute("SELECT * FROM users WHERE university_id = ?", (university_id.strip(),)).fetchone()
    if row is None or not verify_password(password, row["password_hash"]):
        raise MakanakError("Wrong university ID or password.")
    if not row["is_active"]:
        raise MakanakError("This account is deactivated. Contact the administrator.")
    log_action(conn, row["user_id"], "LOGIN", "USER", row["user_id"])
    return dict(row)


def change_password(conn, user_id, old_password, new_password):
    row = conn.execute("SELECT password_hash FROM users WHERE user_id = ?", (user_id,)).fetchone()
    if not verify_password(old_password, row["password_hash"]):
        raise MakanakError("The old password is wrong.")
    if len(new_password) < 6:
        raise MakanakError("The new password must be at least 6 characters.")
    conn.execute("UPDATE users SET password_hash = ? WHERE user_id = ?", (hash_password(new_password), user_id))
    log_action(conn, user_id, "PASSWORD_CHANGED", "USER", user_id)


# ---------------------------------------------------------------- notifications
def get_notifications(conn, user_id, only_unread=False):
    sql = "SELECT * FROM notifications WHERE user_id = ?"
    if only_unread:
        sql += " AND is_read = 0"
    return conn.execute(sql + " ORDER BY notification_id DESC", (user_id,)).fetchall()


def mark_notifications_read(conn, user_id):
    conn.execute("UPDATE notifications SET is_read = 1 WHERE user_id = ?", (user_id,))


# ---------------------------------------------------------------- availability (UC-04)
def inside_time_slot(conn, space_id, start, end):
    """D4: the booking must lie inside one weekly TimeSlot of the space (and not cross midnight)."""
    if start.date() != end.date():
        return False
    row = conn.execute(
        """SELECT 1 FROM time_slots WHERE space_id = ? AND day_of_week = ?
           AND open_time <= ? AND close_time >= ? LIMIT 1""",
        (space_id, DAY_NAMES[start.weekday()], start.strftime("%H:%M"), end.strftime("%H:%M"))).fetchone()
    return row is not None


def interval_is_free(conn, space_id, start, end):
    """D5: no PENDING/CONFIRMED booking of the space overlaps [start, end)."""
    row = conn.execute(
        """SELECT 1 FROM bookings WHERE space_id = ? AND status IN ('PENDING','CONFIRMED')
           AND start_datetime < ? AND end_datetime > ? LIMIT 1""",
        (space_id, end.strftime(DT_FORMAT), start.strftime(DT_FORMAT))).fetchone()
    return row is None


def is_available(conn, space_id, start, end):
    return inside_time_slot(conn, space_id, start, end) and interval_is_free(conn, space_id, start, end)


# ---------------------------------------------------------------- UC-01 search, UC-05 details
def search_spaces(conn, date_text, from_time, to_time, space_type=None, min_capacity=None, building=None):
    start = parse_datetime(f"{date_text.strip()} {from_time.strip()}")
    end = parse_datetime(f"{date_text.strip()} {to_time.strip()}")
    check_window(start, end, get_rules(conn))

    sql = """SELECT s.*, c.name AS campus_name FROM spaces s
             JOIN campuses c ON c.campus_id = s.campus_id WHERE s.is_active = 1"""
    params = []
    if space_type:
        if space_type not in SPACE_TYPES:
            raise MakanakError("Unknown space type. Choose one of: " + ", ".join(SPACE_TYPES))
        sql += " AND s.space_type = ?"
        params.append(space_type)
    if min_capacity:
        sql += " AND s.capacity >= ?"
        params.append(parse_positive_int(min_capacity, "Minimum capacity"))
    if building:
        sql += " AND LOWER(s.building) LIKE ?"
        params.append(f"%{building.strip().lower()}%")
    candidates = conn.execute(sql + " ORDER BY s.building, s.name", params).fetchall()
    return [dict(s) for s in candidates if is_available(conn, s["space_id"], start, end)]


def get_space_details(conn, space_id, date_text):
    space = conn.execute("SELECT * FROM spaces WHERE space_id = ?", (space_id,)).fetchone()
    if space is None:
        raise MakanakError("Space not found.")
    day = parse_date(date_text)
    slots = conn.execute(
        "SELECT open_time, close_time FROM time_slots WHERE space_id = ? AND day_of_week = ? ORDER BY open_time",
        (space_id, DAY_NAMES[day.weekday()])).fetchall()
    booked = conn.execute(
        """SELECT start_datetime, end_datetime, status FROM bookings
           WHERE space_id = ? AND status IN ('PENDING','CONFIRMED') AND start_datetime LIKE ?
           ORDER BY start_datetime""", (space_id, day.strftime("%Y-%m-%d") + "%")).fetchall()
    return {"space": dict(space), "open_slots": [dict(s) for s in slots], "booked": [dict(b) for b in booked]}


# ---------------------------------------------------------------- UC-02 book a space
def book_space(conn, student_id, space_id, start_text, end_text, purpose, attendees):
    start, end = parse_datetime(start_text), parse_datetime(end_text)
    rules = get_rules(conn)
    space = conn.execute("SELECT * FROM spaces WHERE space_id = ?", (space_id,)).fetchone()
    if space is None or not space["is_active"]:
        raise MakanakError("This space does not exist or is not active.")
    if not purpose.strip():
        raise MakanakError("Please enter the purpose of the booking.")
    attendees = parse_positive_int(attendees, "Number of attendees")

    check_window(start, end, rules)
    if (end - start) > timedelta(hours=rules["MAX_BOOKING_HOURS"]):
        raise MakanakError(f"A booking can be at most {rules['MAX_BOOKING_HOURS']} hours.")
    if attendees > space["capacity"]:
        raise MakanakError(f"This space holds at most {space['capacity']} people.")
    if not inside_time_slot(conn, space_id, start, end):
        raise MakanakError("The space is closed at that time (outside its weekly opening hours).")

    with transaction(conn):  # locked, so the checks below and the INSERT cannot be interleaved
        active = conn.execute(
            """SELECT COUNT(*) FROM bookings WHERE student_id = ? AND status IN ('PENDING','CONFIRMED')
               AND end_datetime > ?""", (student_id, now_text())).fetchone()[0]
        if active >= rules["MAX_ACTIVE_BOOKINGS"]:
            raise MakanakError(f"You already have {active} active bookings (maximum {rules['MAX_ACTIVE_BOOKINGS']}).")
        if not interval_is_free(conn, space_id, start, end):
            raise MakanakError("This space is already booked at that time.")

        status = "CONFIRMED" if space["approval_mode"] == "AUTO" else "PENDING"
        booking_id = conn.execute(
            """INSERT INTO bookings (student_id, space_id, start_datetime, end_datetime, purpose,
                                     attendees_count, status) VALUES (?,?,?,?,?,?,?)""",
            (student_id, space_id, start.strftime(DT_FORMAT), end.strftime(DT_FORMAT),
             purpose.strip(), attendees, status)).lastrowid
        if status == "CONFIRMED":
            notify(conn, student_id, f"Your booking #{booking_id} of {space['name']} is confirmed.", booking_id)
        else:
            notify(conn, space["managed_by"],
                   f"New booking request #{booking_id} for {space['name']} is waiting for your decision.", booking_id)
        log_action(conn, student_id, "BOOKING_CREATED", "BOOKING", booking_id, f"status={status}")
    return {"booking_id": booking_id, "status": status, "space_name": space["name"]}


# ---------------------------------------------------------------- UC-06 / UC-07 student bookings
def my_bookings(conn, student_id):
    return conn.execute(
        """SELECT b.*, s.name AS space_name FROM bookings b JOIN spaces s ON s.space_id = b.space_id
           WHERE b.student_id = ? ORDER BY b.start_datetime DESC""", (student_id,)).fetchall()


def cancel_own_booking(conn, student_id, booking_id, reason):
    booking = conn.execute(
        """SELECT b.*, s.name AS space_name, s.managed_by FROM bookings b
           JOIN spaces s ON s.space_id = b.space_id WHERE b.booking_id = ? AND b.student_id = ?""",
        (booking_id, student_id)).fetchone()
    if booking is None:
        raise MakanakError("You have no booking with that number.")
    if booking["status"] not in ("PENDING", "CONFIRMED"):
        raise MakanakError(f"A {booking['status']} booking cannot be cancelled.")
    deadline = parse_datetime(booking["start_datetime"]) - timedelta(hours=get_rules(conn)["CANCEL_DEADLINE_HOURS"])
    if datetime.now() > deadline:
        raise MakanakError("It is too late to cancel this booking (cancellation deadline passed).")
    _cancel(conn, booking, student_id, reason or "Cancelled by the student", notify_user=booking["managed_by"])


def _cancel(conn, booking, actor_id, reason, notify_user):
    with transaction(conn):
        conn.execute(
            "UPDATE bookings SET status = 'CANCELLED', cancelled_at = ?, status_reason = ? WHERE booking_id = ?",
            (now_text(), reason, booking["booking_id"]))
        notify(conn, notify_user,
               f"Booking #{booking['booking_id']} of {booking['space_name']} was cancelled. Reason: {reason}",
               booking["booking_id"])
        log_action(conn, actor_id, "BOOKING_CANCELLED", "BOOKING", booking["booking_id"], reason)


# ---------------------------------------------------------------- staff: spaces (UC-03, UC-08)
def list_campuses(conn):
    return conn.execute("SELECT * FROM campuses ORDER BY campus_id").fetchall()


def my_spaces(conn, staff_id):
    return conn.execute("SELECT * FROM spaces WHERE managed_by = ? ORDER BY space_id", (staff_id,)).fetchall()


def _own_space(conn, staff_id, space_id):
    row = conn.execute("SELECT * FROM spaces WHERE space_id = ? AND managed_by = ?", (space_id, staff_id)).fetchone()
    if row is None:
        raise MakanakError("You are not responsible for a space with that number.")
    return row


def add_space(conn, staff_id, campus_id, name, space_type, building, floor, capacity, facilities, approval_mode):
    if not name.strip() or not building.strip():
        raise MakanakError("Name and building are required.")
    if space_type not in SPACE_TYPES:
        raise MakanakError("Space type must be one of: " + ", ".join(SPACE_TYPES))
    if approval_mode not in APPROVAL_MODES:
        raise MakanakError("Approval mode must be AUTO or REQUIRES_APPROVAL.")
    try:
        floor = int(floor)
    except ValueError:
        raise MakanakError("Floor must be a whole number.")
    capacity = parse_positive_int(capacity, "Capacity")
    if conn.execute("SELECT 1 FROM campuses WHERE campus_id = ?", (campus_id,)).fetchone() is None:
        raise MakanakError("Campus not found.")
    try:
        with transaction(conn):
            space_id = conn.execute(
                """INSERT INTO spaces (campus_id, managed_by, name, space_type, building, floor_number,
                                       capacity, facilities, approval_mode) VALUES (?,?,?,?,?,?,?,?,?)""",
                (campus_id, staff_id, name.strip(), space_type, building.strip(), floor, capacity,
                 facilities.strip(), approval_mode)).lastrowid
            log_action(conn, staff_id, "SPACE_ADDED", "SPACE", space_id, name.strip())
    except Exception as error:
        if "UNIQUE" in str(error):
            raise MakanakError("A space with this name already exists in that building.")
        raise
    return space_id


def update_space(conn, staff_id, space_id, field, value):
    _own_space(conn, staff_id, space_id)
    if field == "name":
        if not value.strip():
            raise MakanakError("Name cannot be empty.")
        value = value.strip()
    elif field == "capacity":
        value = parse_positive_int(value, "Capacity")
    elif field == "facilities":
        value = value.strip()
    elif field == "approval_mode":
        if value not in APPROVAL_MODES:
            raise MakanakError("Approval mode must be AUTO or REQUIRES_APPROVAL.")
    else:
        raise MakanakError("You can edit: name, capacity, facilities, approval_mode.")
    with transaction(conn):
        conn.execute(f"UPDATE spaces SET {field} = ? WHERE space_id = ?", (value, space_id))  # field is whitelisted above
        log_action(conn, staff_id, "SPACE_UPDATED", "SPACE", space_id, f"{field}={value}")


def set_space_active(conn, staff_id, space_id, active):
    _own_space(conn, staff_id, space_id)
    with transaction(conn):
        conn.execute("UPDATE spaces SET is_active = ? WHERE space_id = ?", (1 if active else 0, space_id))
        log_action(conn, staff_id, "SPACE_ACTIVATED" if active else "SPACE_DEACTIVATED", "SPACE", space_id)


def get_time_slots(conn, space_id):
    return conn.execute(
        "SELECT * FROM time_slots WHERE space_id = ? ORDER BY day_of_week, open_time", (space_id,)).fetchall()


def add_time_slot(conn, staff_id, space_id, day, open_time, close_time):
    _own_space(conn, staff_id, space_id)
    day = day.strip().upper()
    if day not in DAY_NAMES:
        raise MakanakError("Day must be one of: " + ", ".join(DAY_NAMES))
    open_time, close_time = parse_time(open_time), parse_time(close_time)
    if open_time >= close_time:
        raise MakanakError("The opening time must be before the closing time.")
    clash = conn.execute(
        """SELECT 1 FROM time_slots WHERE space_id = ? AND day_of_week = ?
           AND open_time < ? AND close_time > ?""", (space_id, day, close_time, open_time)).fetchone()
    if clash:
        raise MakanakError("This slot overlaps an existing slot of the same day.")
    with transaction(conn):
        slot_id = conn.execute(
            "INSERT INTO time_slots (space_id, day_of_week, open_time, close_time) VALUES (?,?,?,?)",
            (space_id, day, open_time, close_time)).lastrowid
        log_action(conn, staff_id, "SLOT_ADDED", "SPACE", space_id, f"{day} {open_time}-{close_time}")
    return slot_id


def delete_time_slot(conn, staff_id, slot_id):
    slot = conn.execute("SELECT * FROM time_slots WHERE slot_id = ?", (slot_id,)).fetchone()
    if slot is None:
        raise MakanakError("Time slot not found.")
    _own_space(conn, staff_id, slot["space_id"])
    with transaction(conn):
        conn.execute("DELETE FROM time_slots WHERE slot_id = ?", (slot_id,))
        log_action(conn, staff_id, "SLOT_DELETED", "SPACE", slot["space_id"])


# ---------------------------------------------------------------- staff: bookings (UC-09, UC-10)
def space_bookings(conn, staff_id, status=None):
    sql = """SELECT b.*, s.name AS space_name, u.full_name AS student_name
             FROM bookings b JOIN spaces s ON s.space_id = b.space_id
             JOIN users u ON u.user_id = b.student_id WHERE s.managed_by = ?"""
    params = [staff_id]
    if status:
        sql += " AND b.status = ?"
        params.append(status)
    return conn.execute(sql + " ORDER BY b.start_datetime", params).fetchall()


def _own_booking(conn, staff_id, booking_id):
    booking = conn.execute(
        """SELECT b.*, s.name AS space_name, s.managed_by FROM bookings b
           JOIN spaces s ON s.space_id = b.space_id WHERE b.booking_id = ?""", (booking_id,)).fetchone()
    if booking is None or booking["managed_by"] != staff_id:
        raise MakanakError("No booking with that number in your spaces.")
    return booking


def approve_booking(conn, staff_id, booking_id):
    booking = _own_booking(conn, staff_id, booking_id)
    if booking["status"] != "PENDING":
        raise MakanakError("Only PENDING bookings can be approved.")
    if parse_datetime(booking["start_datetime"]) <= datetime.now():
        raise MakanakError("This booking has already started; reject it instead.")
    with transaction(conn):
        conn.execute("UPDATE bookings SET status = 'CONFIRMED', decided_by = ?, decided_at = ? WHERE booking_id = ?",
                     (staff_id, now_text(), booking_id))
        notify(conn, booking["student_id"], f"Your booking #{booking_id} of {booking['space_name']} was approved.", booking_id)
        log_action(conn, staff_id, "BOOKING_APPROVED", "BOOKING", booking_id)


def reject_booking(conn, staff_id, booking_id, reason):
    booking = _own_booking(conn, staff_id, booking_id)
    if booking["status"] != "PENDING":
        raise MakanakError("Only PENDING bookings can be rejected.")
    if not reason.strip():
        raise MakanakError("Please give a reason for the rejection.")
    with transaction(conn):
        conn.execute(
            "UPDATE bookings SET status = 'REJECTED', decided_by = ?, decided_at = ?, status_reason = ? WHERE booking_id = ?",
            (staff_id, now_text(), reason.strip(), booking_id))
        notify(conn, booking["student_id"],
               f"Your booking #{booking_id} of {booking['space_name']} was rejected. Reason: {reason.strip()}", booking_id)
        log_action(conn, staff_id, "BOOKING_REJECTED", "BOOKING", booking_id, reason.strip())


def staff_cancel_booking(conn, staff_id, booking_id, reason):
    booking = _own_booking(conn, staff_id, booking_id)
    if booking["status"] not in ("PENDING", "CONFIRMED"):
        raise MakanakError(f"A {booking['status']} booking cannot be cancelled.")
    if not reason.strip():
        raise MakanakError("Please give a reason for the cancellation.")
    _cancel(conn, booking, staff_id, reason.strip(), notify_user=booking["student_id"])


# ---------------------------------------------------------------- administrator (UC-11, UC-12, UC-13)
def list_users(conn):
    return conn.execute("SELECT user_id, university_id, full_name, role, is_active FROM users ORDER BY user_id").fetchall()


def create_user(conn, admin_id, university_id, full_name, email, password, role, detail1, detail2):
    """detail1/detail2 = faculty/academic year for a student, department/job title for staff."""
    role = role.strip().upper()
    if role not in ("STUDENT", "STAFF", "ADMIN"):
        raise MakanakError("Role must be STUDENT, STAFF or ADMIN.")
    if not university_id.strip() or not full_name.strip() or "@" not in email:
        raise MakanakError("University ID, full name and a valid e-mail are required.")
    if len(password) < 6:
        raise MakanakError("The password must be at least 6 characters.")
    if role == "STUDENT":
        year = parse_positive_int(detail2, "Academic year")
        if year > 7:
            raise MakanakError("Academic year must be between 1 and 7.")
    if role == "STAFF" and not detail1.strip():
        raise MakanakError("Department is required for staff.")
    if role == "STUDENT" and not detail1.strip():
        raise MakanakError("Faculty is required for students.")
    try:
        with transaction(conn):
            user_id = conn.execute(
                "INSERT INTO users (university_id, full_name, email, password_hash, role) VALUES (?,?,?,?,?)",
                (university_id.strip(), full_name.strip(), email.strip(), hash_password(password), role)).lastrowid
            if role == "STUDENT":
                conn.execute("INSERT INTO students VALUES (?,?,?)", (user_id, detail1.strip(), int(detail2)))
            elif role == "STAFF":
                conn.execute("INSERT INTO staff VALUES (?,?,?)", (user_id, detail1.strip(), detail2.strip() or None))
            log_action(conn, admin_id, "USER_CREATED", "USER", user_id, f"role={role}")
    except Exception as error:
        if "UNIQUE" in str(error):
            raise MakanakError("That university ID or e-mail is already used.")
        raise
    return user_id


def set_user_active(conn, admin_id, user_id, active):
    if user_id == admin_id and not active:
        raise MakanakError("You cannot deactivate your own account.")
    if conn.execute("SELECT 1 FROM users WHERE user_id = ?", (user_id,)).fetchone() is None:
        raise MakanakError("User not found.")
    with transaction(conn):
        conn.execute("UPDATE users SET is_active = ? WHERE user_id = ?", (1 if active else 0, user_id))
        log_action(conn, admin_id, "USER_ACTIVATED" if active else "USER_DEACTIVATED", "USER", user_id)


def list_all_spaces(conn):
    return conn.execute(
        """SELECT s.*, u.full_name AS manager_name FROM spaces s JOIN users u ON u.user_id = s.managed_by
           ORDER BY s.space_id""").fetchall()


def assign_space_to_staff(conn, admin_id, space_id, staff_id):
    staff = conn.execute("SELECT 1 FROM users WHERE user_id = ? AND role = 'STAFF' AND is_active = 1",
                         (staff_id,)).fetchone()
    if staff is None:
        raise MakanakError("The chosen user must be an active staff member.")
    if conn.execute("SELECT 1 FROM spaces WHERE space_id = ?", (space_id,)).fetchone() is None:
        raise MakanakError("Space not found.")
    with transaction(conn):
        conn.execute("UPDATE spaces SET managed_by = ? WHERE space_id = ?", (staff_id, space_id))
        log_action(conn, admin_id, "SPACE_ASSIGNED", "SPACE", space_id, f"staff_id={staff_id}")


def list_settings(conn):
    return conn.execute("SELECT * FROM system_settings ORDER BY setting_key").fetchall()


def update_setting(conn, admin_id, key, value):
    key = key.strip().upper()
    if conn.execute("SELECT 1 FROM system_settings WHERE setting_key = ?", (key,)).fetchone() is None:
        raise MakanakError("Unknown setting key.")
    value = parse_positive_int(value, "The value")
    with transaction(conn):
        conn.execute("UPDATE system_settings SET setting_value = ?, updated_by = ?, updated_at = ? WHERE setting_key = ?",
                     (str(value), admin_id, now_text(), key))
        log_action(conn, admin_id, "SETTING_UPDATED", "SETTING", None, f"{key}={value}")


def activity_log(conn, limit=30):
    return conn.execute(
        """SELECT l.*, u.university_id FROM activity_logs l LEFT JOIN users u ON u.user_id = l.user_id
           ORDER BY l.log_id DESC LIMIT ?""", (limit,)).fetchall()
