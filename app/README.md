# Makanak – Python Console Application

A simple implementation of the Makanak design. It runs in the terminal, uses only the Python standard library and stores data in a local SQLite file.

## Requirements
- Python 3.8 or newer. Nothing to install.

## Run

```bash
cd app
python main.py
```

On the first run the database file `makanak.db` is created with demo data. To start again from scratch, delete `makanak.db`.

## Demo accounts

| Role | University ID | Password |
|---|---|---|
| Administrator | `A0001` | `admin123` |
| Staff (Computer Science) | `S1001` | `staff123` |
| Staff (Student Activities) | `S1002` | `staff123` |
| Student | `20240001` | `student123` |
| Student | `20240002` | `student123` |

Date format is `YYYY-MM-DD` and time format is `HH:MM` (24-hour). Spaces are open Saturday to Thursday, 08:00–20:00, in the demo data.

## What each role can do

| Role | Menu actions |
|---|---|
| Student | Search available spaces, view space details, book a space, view my bookings, cancel a booking, notifications, change password |
| Staff | Add and edit spaces, activate/deactivate a space, set weekly availability, view bookings of my spaces, approve/reject pending bookings, cancel a booking, notifications |
| Administrator | List users, create users, activate/deactivate users, assign spaces to staff, change booking rules, view the activity log |

## Files

| File | Purpose |
|---|---|
| `main.py` | Starts the program |
| `menus.py` | Console menus for the three actors |
| `services.py` | All business rules (search, booking, approval, cancellation, administration) |
| `database.py` | SQLite tables (same design as `database/schema.sql`) and demo data |
| `security.py` | Salted password hashing |

## How it follows the design

- **Booking workflow (D1, D2):** an `AUTO` space gives a `CONFIRMED` booking at once; a `REQUIRES_APPROVAL` space gives `PENDING` until staff approve (`CONFIRMED`) or reject (`REJECTED`). Students or staff can cancel (`CANCELLED`).
- **Availability (D3, D4):** a booking must fit inside one weekly time slot of the space on a single day.
- **No double booking (D5):** a `PENDING` or `CONFIRMED` booking blocks its interval; rejected and cancelled bookings free it; back-to-back bookings are allowed. The check and the insert run inside one locked transaction (`BEGIN IMMEDIATE`).
- **Rules (D6, D10):** maximum duration, advance window, maximum active bookings and cancellation deadline are read from `system_settings`, so the administrator can change them without touching the code. Attendees may not exceed the capacity.
- **Responsible staff (D7):** only the staff member responsible for a space can edit it or decide its bookings.
- **Notifications and audit (D8, NFR-08):** status changes create in-app notifications and every important action is written to the activity log.

## Differences from the design documents
- The design targets PostgreSQL, where the overlap rule is a database `EXCLUDE` constraint. SQLite has no such constraint, so the rule is enforced in `services.book_space()` inside a locked transaction instead.
- The administrator creates accounts with a role, but changing the role of an existing account is not implemented.
- The interface is a console menu; web or mobile screens are outside this project.
