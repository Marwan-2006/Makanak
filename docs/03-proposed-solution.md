# C. Proposed Solution

## C.1 How Makanak Addresses the Problems

| Problem | Makanak's Response |
|---|---|
| Students cannot see available spaces | Search by date, time, type, capacity and building |
| Booking uncertainty | Instant confirmation for `AUTO` spaces and a visible booking status |
| Double booking | Overlap check before saving, enforced again by the database (D5) |
| Manual staff workload | Staff approval is needed only for `REQUIRES_APPROVAL` spaces |
| Unused blocked slots | Students cancel online before the deadline, freeing the space |
| No monitoring or accountability | Every booking and administrative action is logged |

## C.2 General Workflow
1. The Administrator creates user accounts and assigns responsible staff to spaces.
2. Staff register spaces, define each space's weekly availability and choose its approval mode.
3. A student signs in, searches by criteria and views the details of a suitable space.
4. The student selects a time interval and submits a booking.
5. The system validates the request against decisions D4 to D6.
6. For an `AUTO` space the booking becomes `CONFIRMED` immediately. For a `REQUIRES_APPROVAL` space it becomes `PENDING`, and the responsible staff member approves it (`CONFIRMED`) or rejects it (`REJECTED`).
7. The student is notified in-app and can later view or cancel the booking (`CANCELLED`).

## C.3 Expected Benefits
- Better use of existing facilities.
- Less time spent by students searching and by staff coordinating.
- Elimination of double bookings.
- Transparent, consistent rules for all students.
- Usage data to support decisions on space and equipment.
