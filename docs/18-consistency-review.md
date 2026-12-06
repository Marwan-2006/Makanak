# Final Consistency Review

## 1. Requirements traceability

| Requirement | Use case | Class diagram | Database |
|---|---|---|---|
| FR-01 Authentication | Precondition of all | `User.login`, `User.role` | `users` |
| FR-02 Manage users and roles | UC-11 | `Administrator.createUser/updateUser/assignRole` | `users`, `students`, `staff` |
| FR-03 Staff permissions | UC-11 | `Administrator.assignSpaceToStaff`, `Staff–Space` | `spaces.managed_by` |
| FR-04 System settings | UC-12 | `SystemSetting`, `Administrator.updateSetting` | `system_settings` |
| FR-05 Monitor activity | UC-13 | `ActivityLog`, `Administrator.viewActivityLog` | `activity_logs` |
| FR-06 Manage spaces | UC-03 | `Staff.addSpace/updateSpace/deactivateSpace`, `Space`, `Campus` | `spaces`, `campuses` |
| FR-07 Availability schedules | UC-08 | `TimeSlot`, `Staff.setAvailability` | `time_slots` |
| FR-08 Search | UC-01, UC-04 | `Student.searchSpaces`, `Space.findAvailable`, `SearchCriteria` | queries on `spaces`, `time_slots`, `bookings` |
| FR-09 View details | UC-05, UC-04 | `Space.getTimeSlots`, `Space.getBookingsOn` | `spaces`, `time_slots`, `bookings` |
| FR-10 Book | UC-02 | `Student.bookSpace`, `Booking.create/validateRules/confirm/markPending` | `bookings` + exclusion constraint |
| FR-11 Manage bookings | UC-09, UC-10 | `Staff.viewSpaceBookings/approveBooking/rejectBooking/cancelBooking`, `Booking.approve/reject/cancel` | `bookings.decided_by` |
| FR-12 View and cancel own | UC-06, UC-07 | `Student.viewMyBookings/cancelBooking`, `Notification` | `bookings`, `notifications` |

## 2. Checks performed and issues resolved

| Check | Result |
|---|---|
| Booking statuses identical in requirements, use cases, activity, class and schema (`PENDING`, `CONFIRMED`, `REJECTED`, `CANCELLED`) | Consistent |
| Approval mode names identical everywhere (`AUTO`, `REQUIRES_APPROVAL`) | Consistent |
| Every message in the sequence diagrams maps to an operation in the Class Diagram (`Space.findAvailable`, `Space.isAvailable`, `Space.getTimeSlots`, `Space.getBookingsOn`, `SearchCriteria.validate`, `SystemSetting.getBookingRules`, `Booking.create`, `Booking.validateRules`, `Booking.confirm`, `Booking.markPending`, `Notification.create`) | Consistent |
| Every class attribute has a column (camelCase → snake_case) and vice versa, except `SearchCriteria` (transient) | Consistent |
| `Space.type` renamed to `spaceType` and `floor` to `floorNumber` in the Class Diagram, to match the columns `space_type` and `floor_number` and avoid reserved-word clashes | Resolved |
| `Booking` carries `statusReason`, `decidedAt`, `cancelledAt` in both the class and the table | Consistent |
| Use cases UC-11 merges FR-02 and FR-03 (Part 1 listed them as separate admin interactions); the requirement table and actor section now reference UC-11 for both | Resolved |
| Overlap rule: same wording in D5, FR-10, NFR-03, UC-02 (E2), activity diagram and the `EXCLUDE` constraint, including half-open intervals and exclusion of `REJECTED`/`CANCELLED` | Consistent |
| `Administrator` has no table by design (D11), which is stated in the ERD and database sections | Documented |
| No use case exists for Login; authentication is declared as a precondition | Documented |
| Excluded by the brief: test cases and UI designs | Respected. A simple Python console application was added afterwards on request (folder `app/`); it follows decisions D1 to D11 and the documents above are unchanged. |

## 3. Validation of diagram sources
- All six PlantUML diagrams (use case, two activity, two sequence, class) were rendered with PlantUML 1.2024.7 without syntax errors.
- `database/schema.sql` was parsed successfully with the PostgreSQL parser (18 statements).
- The Mermaid ERD follows the standard `erDiagram` syntax and renders natively on GitHub.
