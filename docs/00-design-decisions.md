# 0. Core Design Decisions

These decisions fix the names and rules used in every section, diagram and table of the project.

| # | Decision | Justification |
|---|---|---|
| D1 | Each space has an **approval mode**: `AUTO` or `REQUIRES_APPROVAL`. Study rooms, meeting rooms and activity rooms are normally `AUTO`; computer labs and university halls are normally `REQUIRES_APPROVAL`. | Keeps booking simple; staff approval is not forced on every booking. |
| D2 | Booking statuses: `PENDING`, `CONFIRMED`, `REJECTED`, `CANCELLED`. | A small, closed lifecycle. |
| D3 | **Availability** is a weekly recurring schedule stored as `TimeSlot` records (day of week, opening time, closing time) per space. | Matches the fixed weekly timetables of Egyptian universities. |
| D4 | A booking is one continuous interval (`startDateTime`, `endDateTime`) and must lie entirely inside a single `TimeSlot` of its space. | Prevents bookings outside operating hours. |
| D5 | **Conflict rule:** two bookings of the same space may not overlap if both are `PENDING` or `CONFIRMED`. `REJECTED` and `CANCELLED` bookings free the interval. Intervals are half-open, so back-to-back bookings are allowed. | Prevents double booking, including while a request awaits approval. |
| D6 | System-wide rules set by the Administrator: `MAX_BOOKING_HOURS` (default 3), `ADVANCE_DAYS` (default 14), `MAX_ACTIVE_BOOKINGS` per student (default 3), `CANCEL_DEADLINE_HOURS` (default 2). A booking must also not exceed the space capacity (`attendeesCount <= capacity`). | Realistic, configurable, and supports "Manage system-wide settings". |
| D7 | Each space has exactly one responsible staff member. The Administrator manages staff permissions by assigning roles and space responsibility. | Gives "Manage staff permissions" a concrete, simple meaning. |
| D8 | Notifications are in-app only. | Keeps scope suitable for a third-year project. |
| D9 | Users sign in with university ID and password. Accounts are created by the Administrator; there is no self-registration. | Matches a closed, university-managed user base. |
| D10 | "Active booking" means a booking with status `PENDING` or `CONFIRMED` whose end time is in the future. | Defines the per-student limit precisely. |
| D11 | The Administrator role has no extra attributes, so it is stored only as `role = 'ADMIN'` in `users`. Students and staff have their own detail tables. | Class-table inheritance without empty tables. |
