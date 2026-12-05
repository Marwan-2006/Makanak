# E. Project Scope

## E.1 Included
- Authentication and role-based access for Student, Staff and Administrator.
- User account, role and staff-permission management.
- Space catalogue management (add, update, deactivate).
- Weekly availability schedule management per space.
- Search, availability viewing, booking, cancellation and personal booking lists.
- Optional approval workflow per space (D1).
- In-app notifications about booking status changes.
- System-wide booking rule settings and an activity log.

## E.2 Excluded
- Online payments or fees.
- Recurring bookings, waiting lists and booking transfers.
- Integration with the student information system or course timetables.
- Hardware integration (door locks, QR/RFID check-in).
- Native mobile apps, e-mail or SMS notifications.
- Equipment or catering reservation.
- Analytics dashboards beyond the activity log.

## E.3 Limitations and Boundaries
- Designed for one university; each space belongs to a campus of that university.
- Availability is weekly and recurring. One-off closures (holidays, exams) are handled by staff deactivating the space or cancelling affected bookings.
- A booking is a single continuous interval up to `MAX_BOOKING_HOURS`.
- Accounts are provisioned by the Administrator from existing university records.
- A stable internet connection is assumed.
