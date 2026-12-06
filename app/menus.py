"""Console menus for the three actors: Student, Staff, Administrator."""
import getpass

import services as svc
from services import MakanakError


# ---------------------------------------------------------------- small helpers
def ask(prompt):
    return input(prompt + ": ").strip()


def run_action(action):
    """Run one menu action; business-rule errors are printed instead of crashing the program."""
    try:
        action()
    except MakanakError as error:
        print(f"\n  ! {error}")
    print()


def show_spaces(rows):
    if not rows:
        print("  (none)")
        return
    print(f"  {'ID':<4}{'Name':<20}{'Type':<15}{'Cap':<5}{'Building':<25}{'Approval'}")
    for s in rows:
        print(f"  {s['space_id']:<4}{s['name']:<20}{s['space_type']:<15}{s['capacity']:<5}"
              f"{s['building']:<25}{s['approval_mode']}")


def show_bookings(rows, with_student=False):
    if not rows:
        print("  (none)")
        return
    for b in rows:
        who = f" | student: {b['student_name']}" if with_student else ""
        reason = f" | reason: {b['status_reason']}" if b["status_reason"] else ""
        print(f"  #{b['booking_id']} {b['space_name']} | {b['start_datetime']} -> {b['end_datetime']} "
              f"| {b['status']}{who} | {b['purpose']}{reason}")


def show_notifications(conn, user):
    rows = svc.get_notifications(conn, user["user_id"])
    if not rows:
        print("  (no notifications)")
    for n in rows[:15]:
        mark = " " if n["is_read"] else "*"
        print(f"  {mark} [{n['created_at']}] {n['message']}")
    svc.mark_notifications_read(conn, user["user_id"])


def unread_count(conn, user):
    return len(svc.get_notifications(conn, user["user_id"], only_unread=True))


def run_menu(conn, user, title, options):
    """options: list of (label, function). Returns when the user logs out."""
    while True:
        unread = unread_count(conn, user)
        note = f"   ({unread} new notification{'s' if unread != 1 else ''})" if unread else ""
        print(f"=== {title} - {user['full_name']}{note} ===")
        for number, (label, _) in enumerate(options, start=1):
            print(f"  {number}. {label}")
        print("  0. Log out")
        choice = ask("Choose")
        print()
        if choice == "0":
            return
        if choice.isdigit() and 1 <= int(choice) <= len(options):
            run_action(options[int(choice) - 1][1])
        else:
            print("  ! Invalid choice.\n")


# ---------------------------------------------------------------- student
def student_menu(conn, user):
    def search():
        print("Search available spaces (leave optional filters empty)")
        date = ask("Date (YYYY-MM-DD)")
        from_time = ask("From time (HH:MM)")
        to_time = ask("To time (HH:MM)")
        print("  Types: " + ", ".join(svc.SPACE_TYPES))
        space_type = ask("Type (optional)").upper() or None
        capacity = ask("Minimum capacity (optional)") or None
        building = ask("Building (optional)") or None
        results = svc.search_spaces(conn, date, from_time, to_time, space_type, capacity, building)
        print()
        if not results:
            print("  No spaces are available. Try another time or fewer filters.")
            return
        print(f"  {len(results)} available space(s):")
        show_spaces(results)
        print("\n  Tip: use 'View space details' to see a space's opening hours and booked times.")

    def details():
        space_id = svc.parse_positive_int(ask("Space ID"), "Space ID")
        info = svc.get_space_details(conn, space_id, ask("Date (YYYY-MM-DD)"))
        s = info["space"]
        print(f"\n  {s['name']} ({s['space_type']}) - {s['building']}, floor {s['floor_number']}")
        print(f"  Capacity: {s['capacity']} | Facilities: {s['facilities'] or '-'} | Approval: {s['approval_mode']}")
        print("  Open hours that day: " + (", ".join(f"{x['open_time']}-{x['close_time']}" for x in info["open_slots"]) or "closed"))
        print("  Already booked: " + (", ".join(f"{b['start_datetime'][11:]}-{b['end_datetime'][11:]}" for b in info["booked"]) or "nothing"))

    def book():
        space_id = svc.parse_positive_int(ask("Space ID"), "Space ID")
        date = ask("Date (YYYY-MM-DD)")
        start = f"{date} {ask('Start time (HH:MM)')}"
        end = f"{date} {ask('End time (HH:MM)')}"
        purpose = ask("Purpose")
        attendees = ask("Number of attendees")
        result = svc.book_space(conn, user["user_id"], space_id, start, end, purpose, attendees)
        if result["status"] == "CONFIRMED":
            print(f"\n  Booking #{result['booking_id']} is CONFIRMED for {result['space_name']}.")
        else:
            print(f"\n  Booking #{result['booking_id']} is PENDING: staff must approve it first.")

    def my_bookings():
        show_bookings(svc.my_bookings(conn, user["user_id"]))

    def cancel():
        show_bookings(svc.my_bookings(conn, user["user_id"]))
        booking_id = svc.parse_positive_int(ask("\nBooking number to cancel"), "Booking number")
        svc.cancel_own_booking(conn, user["user_id"], booking_id, ask("Reason (optional)"))
        print("\n  Booking cancelled.")

    run_menu(conn, user, "Student", [
        ("Search available spaces", search),
        ("View space details", details),
        ("Book a space", book),
        ("My bookings", my_bookings),
        ("Cancel a booking", cancel),
        ("Notifications", lambda: show_notifications(conn, user)),
        ("Change password", lambda: change_password(conn, user)),
    ])


def change_password(conn, user):
    old = getpass.getpass("Old password: ")
    new = getpass.getpass("New password (min 6 characters): ")
    svc.change_password(conn, user["user_id"], old, new)
    print("\n  Password changed.")


# ---------------------------------------------------------------- staff
def staff_menu(conn, user):
    uid = user["user_id"]

    def list_spaces():
        show_spaces(svc.my_spaces(conn, uid))

    def add_space():
        for c in svc.list_campuses(conn):
            print(f"  Campus {c['campus_id']}: {c['name']}")
        campus = svc.parse_positive_int(ask("Campus ID"), "Campus ID")
        name, building = ask("Space name"), ask("Building")
        print("  Types: " + ", ".join(svc.SPACE_TYPES))
        stype = ask("Type").upper()
        floor, capacity = ask("Floor (0 = ground)"), ask("Capacity")
        facilities = ask("Facilities (optional)")
        mode = ask("Approval mode (AUTO / REQUIRES_APPROVAL)").upper()
        space_id = svc.add_space(conn, uid, campus, name, stype, building, floor, capacity, facilities, mode)
        print(f"\n  Space #{space_id} added. Now add its opening hours (menu: Set availability).")

    def edit_space():
        list_spaces()
        space_id = svc.parse_positive_int(ask("\nSpace ID"), "Space ID")
        field = ask("Field to change (name / capacity / facilities / approval_mode)").lower()
        value = ask("New value")
        svc.update_space(conn, uid, space_id, field, value.upper() if field == "approval_mode" else value)
        print("\n  Space updated.")

    def toggle_space():
        list_spaces()
        space_id = svc.parse_positive_int(ask("\nSpace ID"), "Space ID")
        active = ask("Activate or deactivate? (A/D)").upper() == "A"
        svc.set_space_active(conn, uid, space_id, active)
        print("\n  Space activated." if active else "\n  Space deactivated.")

    def availability():
        list_spaces()
        space_id = svc.parse_positive_int(ask("\nSpace ID"), "Space ID")
        for slot in svc.get_time_slots(conn, space_id):
            print(f"  slot {slot['slot_id']}: {slot['day_of_week']} {slot['open_time']}-{slot['close_time']}")
        if ask("Add (A) or delete (D) a slot?").upper() == "D":
            svc.delete_time_slot(conn, uid, svc.parse_positive_int(ask("Slot ID"), "Slot ID"))
            print("\n  Slot deleted.")
        else:
            print("  Days: " + ", ".join(svc.DAY_NAMES))
            svc.add_time_slot(conn, uid, space_id, ask("Day"), ask("Opening time (HH:MM)"), ask("Closing time (HH:MM)"))
            print("\n  Slot added.")

    def bookings():
        show_bookings(svc.space_bookings(conn, uid), with_student=True)

    def decide():
        pending = svc.space_bookings(conn, uid, "PENDING")
        show_bookings(pending, with_student=True)
        if not pending:
            return
        booking_id = svc.parse_positive_int(ask("\nBooking number"), "Booking number")
        if ask("Approve (A) or reject (R)?").upper() == "A":
            svc.approve_booking(conn, uid, booking_id)
            print("\n  Booking approved (CONFIRMED).")
        else:
            svc.reject_booking(conn, uid, booking_id, ask("Reason for rejection"))
            print("\n  Booking rejected.")

    def cancel():
        show_bookings(svc.space_bookings(conn, uid), with_student=True)
        booking_id = svc.parse_positive_int(ask("\nBooking number to cancel"), "Booking number")
        svc.staff_cancel_booking(conn, uid, booking_id, ask("Reason"))
        print("\n  Booking cancelled and the student was notified.")

    run_menu(conn, user, "Staff", [
        ("My spaces", list_spaces),
        ("Add a space", add_space),
        ("Edit a space", edit_space),
        ("Activate / deactivate a space", toggle_space),
        ("Set availability (weekly opening hours)", availability),
        ("View bookings of my spaces", bookings),
        ("Approve / reject pending bookings", decide),
        ("Cancel a booking", cancel),
        ("Notifications", lambda: show_notifications(conn, user)),
        ("Change password", lambda: change_password(conn, user)),
    ])


# ---------------------------------------------------------------- administrator
def admin_menu(conn, user):
    uid = user["user_id"]

    def users():
        for u in svc.list_users(conn):
            print(f"  {u['user_id']:<4}{u['university_id']:<12}{u['full_name']:<24}{u['role']:<9}"
                  f"{'active' if u['is_active'] else 'DEACTIVATED'}")

    def create():
        role = ask("Role (STUDENT / STAFF / ADMIN)").upper()
        uni_id, name, email = ask("University ID"), ask("Full name"), ask("E-mail")
        password = getpass.getpass("Password (min 6 characters): ")
        d1 = d2 = ""
        if role == "STUDENT":
            d1, d2 = ask("Faculty"), ask("Academic year (1-7)")
        elif role == "STAFF":
            d1, d2 = ask("Department"), ask("Job title (optional)")
        new_id = svc.create_user(conn, uid, uni_id, name, email, password, role, d1, d2)
        print(f"\n  User #{new_id} created.")

    def toggle_user():
        users()
        user_id = svc.parse_positive_int(ask("\nUser ID"), "User ID")
        active = ask("Activate or deactivate? (A/D)").upper() == "A"
        svc.set_user_active(conn, uid, user_id, active)
        print("\n  Account activated." if active else "\n  Account deactivated.")

    def assign():
        for s in svc.list_all_spaces(conn):
            print(f"  space {s['space_id']}: {s['name']} - managed by {s['manager_name']} (user {s['managed_by']})")
        space_id = svc.parse_positive_int(ask("\nSpace ID"), "Space ID")
        staff_id = svc.parse_positive_int(ask("User ID of the new responsible staff member"), "User ID")
        svc.assign_space_to_staff(conn, uid, space_id, staff_id)
        print("\n  Space assigned.")

    def settings():
        for s in svc.list_settings(conn):
            print(f"  {s['setting_key']:<24}{s['setting_value']:<5}{s['description']}")
        if ask("\nChange a setting? (y/n)").lower() == "y":
            svc.update_setting(conn, uid, ask("Setting key"), ask("New value"))
            print("\n  Setting updated.")

    def log():
        for row in svc.activity_log(conn):
            print(f"  [{row['created_at']}] {row['university_id'] or '-':<10}{row['action']:<18}"
                  f"{row['entity_type']} {row['entity_id'] or ''} {row['details'] or ''}")

    run_menu(conn, user, "Administrator", [
        ("List users", users),
        ("Create a user", create),
        ("Activate / deactivate a user", toggle_user),
        ("Assign a space to a staff member", assign),
        ("System settings (booking rules)", settings),
        ("Activity log", log),
        ("Change password", lambda: change_password(conn, user)),
    ])


# ---------------------------------------------------------------- login loop
def run(conn):
    print("=" * 52)
    print("  Makanak - University Space Booking System")
    print("=" * 52 + "\n")
    while True:
        university_id = ask("University ID (press Enter to exit)")
        if not university_id:
            print("Goodbye!")
            return
        try:
            user = svc.login(conn, university_id, getpass.getpass("Password: "))
        except MakanakError as error:
            print(f"\n  ! {error}\n")
            continue
        print()
        {"STUDENT": student_menu, "STAFF": staff_menu, "ADMIN": admin_menu}[user["role"]](conn, user)
