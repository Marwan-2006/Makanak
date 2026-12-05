# F. Functional Requirements

| ID | Name | Description | Use case |
|---|---|---|---|
| **FR-01** | User Authentication and Role-Based Access | The system shall let users sign in with university ID and password and shall restrict each function to the roles allowed to use it (Student, Staff, Administrator). | Precondition of all |
| **FR-02** | Manage User Accounts and Roles | The Administrator shall create, update, activate, deactivate and assign roles to user accounts. | UC-11 |
| **FR-03** | Manage Staff Permissions | The Administrator shall assign each space to a responsible staff member and revoke or reassign that responsibility. | UC-11 |
| **FR-04** | Manage System Settings | The Administrator shall configure the booking rules: maximum duration, advance booking window, maximum active bookings per student and cancellation deadline. | UC-12 |
| **FR-05** | Monitor System Activity | The Administrator shall view a chronological activity log of key events (sign-ins, booking creation, approval, cancellation, account and settings changes). | UC-13 |
| **FR-06** | Manage Spaces | Staff shall add, update and deactivate spaces, specifying name, type, campus, building, floor, capacity, facilities and approval mode. | UC-03 |
| **FR-07** | Set Availability Schedules | Staff shall define and modify the weekly time slots (day, opening time, closing time) during which each space may be booked. | UC-08 |
| **FR-08** | Search Available Spaces | A student shall search for spaces by date, time range and optionally type, minimum capacity and building. The system shall return only active spaces that are free for the requested interval. | UC-01, UC-04 |
| **FR-09** | View Space Details and Availability | A student shall view a space's details and its available times for a chosen date. | UC-05, UC-04 |
| **FR-10** | Book a Space | A student shall book an available space for a chosen interval. The system shall validate the request (D4 to D6), reject overlaps, and set the status to `CONFIRMED` for `AUTO` spaces or `PENDING` for `REQUIRES_APPROVAL` spaces. | UC-02 |
| **FR-11** | Manage Space Bookings | Staff shall view bookings of the spaces they are responsible for, approve or reject `PENDING` bookings, and cancel a booking when necessary, giving a reason. | UC-09, UC-10 |
| **FR-12** | View and Cancel Personal Bookings | A student shall view their bookings and statuses and cancel a `PENDING` or `CONFIRMED` booking before the cancellation deadline. The system shall notify the student of every status change and free the interval on cancellation or rejection. | UC-06, UC-07 |
