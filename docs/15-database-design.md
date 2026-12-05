# O. Database Design

The relational schema is derived from the ERD (section N). The complete DDL is in [`database/schema.sql`](../database/schema.sql) (PostgreSQL 13+). It is a design artefact for the schema, not application code.

## O.1 Tables

| Table | Primary Key | Foreign Keys | Purpose |
|---|---|---|---|
| `campuses` | `campus_id` | – | University campuses |
| `users` | `user_id` | – | Common account data for all roles |
| `students` | `user_id` | `user_id` → `users` | Student details |
| `staff` | `user_id` | `user_id` → `users` | Staff details |
| `spaces` | `space_id` | `campus_id` → `campuses`; `managed_by` → `staff` | Reservable spaces |
| `time_slots` | `slot_id` | `space_id` → `spaces` | Weekly availability |
| `bookings` | `booking_id` | `student_id` → `students`; `space_id` → `spaces`; `decided_by` → `staff` | Reservations |
| `notifications` | `notification_id` | `user_id` → `users`; `booking_id` → `bookings` | In-app messages |
| `activity_logs` | `log_id` | `user_id` → `users` | Audit trail |
| `system_settings` | `setting_key` | `updated_by` → `users` | Booking rules |

## O.2 Constraints by table

| Table | Constraints |
|---|---|
| `campuses` | `name` UNIQUE |
| `users` | `university_id` UNIQUE; `email` UNIQUE; `role` in (`STUDENT`,`STAFF`,`ADMIN`) |
| `students` | `academic_year` between 1 and 7 |
| `spaces` | `capacity` > 0; `space_type` in the `SpaceType` values; `approval_mode` in (`AUTO`,`REQUIRES_APPROVAL`); UNIQUE (`campus_id`,`building`,`name`) |
| `time_slots` | `day_of_week` in the seven day names; `open_time` < `close_time`; UNIQUE (`space_id`,`day_of_week`,`open_time`) |
| `bookings` | `end_datetime` > `start_datetime`; `attendees_count` > 0; `status` in the four statuses; a `REJECTED` booking must have `decided_by` and `status_reason`; a `CANCELLED` booking must have `cancelled_at`; **no-overlap constraint** (below) |

## O.3 Double-booking prevention

```sql
CONSTRAINT ex_no_overlapping_bookings
    EXCLUDE USING gist (
        space_id WITH =,
        tstzrange(start_datetime, end_datetime, '[)') WITH &&
    ) WHERE (status IN ('PENDING','CONFIRMED'))
```

- Two rows with the same `space_id` and overlapping time ranges cannot both be `PENDING` or `CONFIRMED` (decision D5).
- Rows that are `REJECTED` or `CANCELLED` are excluded by the `WHERE` clause, so the interval is free again.
- The range is half-open (`[)`), so a booking ending at 11:00 and another starting at 11:00 do not conflict.
- Because the database enforces the rule, it holds even when two students submit at the same moment (NFR-03). The application checks overlap first only to give a friendly message.

## O.4 Rules enforced outside the table constraints

| Rule | Where enforced | Reason |
|---|---|---|
| Booking lies inside one `TimeSlot` (D4) | Application (`TimeSlot.covers`, `Space.isAvailable`) | Needs a comparison against another table. |
| Duration, advance window, active-booking limit, attendees ≤ capacity (D6) | Application (`Booking.validateRules`) | Values are configurable in `system_settings`. |
| `users.role` matches the existence of a `students` / `staff` row | Application (account creation transaction) | Keeps the schema simple. |
| Cancellation deadline | Application | Depends on `CANCEL_DEADLINE_HOURS`. |

## O.5 Default reference data

`system_settings` is seeded with `MAX_BOOKING_HOURS = 3`, `ADVANCE_DAYS = 14`, `MAX_ACTIVE_BOOKINGS = 3` and `CANCEL_DEADLINE_HOURS = 2`.
