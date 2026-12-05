# J. Use Case Descriptions

## J.1 UC-01 – Search Available Spaces

| Field | Description |
|---|---|
| **Use Case Name** | Search Available Spaces |
| **Use Case ID** | UC-01 |
| **Primary Actor** | Student |
| **Secondary Actors** | None |
| **Description** | A student looks for university spaces that are free during a chosen date and time range, optionally filtered by type, capacity and building. |
| **Related requirements** | FR-08, FR-09 |
| **Includes / Extended by** | Includes UC-04 Check Availability. Extended by UC-05 View Space Details. |
| **Preconditions** | 1. The student is signed in and the account is active.<br>2. At least one active space with a weekly schedule exists. |
| **Postconditions** | **Success:** a list of available spaces is displayed (possibly with details of one space). No data is changed.<br>**Failure:** an explanatory message is displayed and no data is changed. |
| **Trigger** | The student opens the Search Spaces page. |

**Main Success Scenario**

| Step | Actor | Action |
|---|---|---|
| 1 | Student | Opens the Search Spaces page. |
| 2 | Student | Enters the date and time range and, optionally, space type, minimum capacity and building. |
| 3 | System | Validates the criteria (date and time range present, start before end, date within `ADVANCE_DAYS`). |
| 4 | System | Retrieves active spaces matching type, capacity and building. |
| 5 | System | Checks availability (UC-04): keeps spaces whose `TimeSlot` covers the interval and that have no overlapping `PENDING` or `CONFIRMED` booking. |
| 6 | System | Displays the available spaces (name, type, capacity, location, approval mode). |
| 7 | Student | Selects a space to view its details (UC-05, optional). |
| 8 | System | Displays the space details, facilities and available times. |

**Alternative Flows**

| ID | Condition | Flow |
|---|---|---|
| A1 | Criteria invalid at step 3 | System displays a validation message; the student corrects the criteria and returns to step 2. |
| A2 | No space is available at step 5 | System displays "No spaces available" and suggests changing the date, time or filters. The use case ends. |
| A3 | Student does not open a space at step 7 | The use case ends after step 6. |

**Exception Flows**

| ID | Condition | Flow |
|---|---|---|
| E1 | Database unavailable at step 4 | System displays "Service temporarily unavailable"; the use case ends. |
| E2 | Session expired | System redirects the student to sign in; the criteria are not lost. |

---

## J.2 UC-02 – Book a Space

| Field | Description |
|---|---|
| **Use Case Name** | Book a Space |
| **Use Case ID** | UC-02 |
| **Primary Actor** | Student |
| **Secondary Actors** | University Staff (only for spaces that require approval) |
| **Description** | A student reserves an available space for a continuous time interval. The booking is confirmed at once or sent for staff approval, depending on the space's approval mode. |
| **Related requirements** | FR-10, FR-12 (notification), NFR-03 |
| **Includes / Extended by** | Includes UC-04 Check Availability. |
| **Preconditions** | 1. The student is signed in and the account is active.<br>2. The space exists and is active.<br>3. The student has selected a space (for example from UC-01). |
| **Postconditions** | **Success (AUTO):** a booking with status `CONFIRMED` is stored, the interval is blocked and the student is notified.<br>**Success (REQUIRES_APPROVAL):** a booking with status `PENDING` is stored, the interval is blocked and the responsible staff member is notified.<br>**Failure:** no booking is stored. |
| **Trigger** | The student chooses "Book" for a space. |

**Business rules:** the interval lies inside one `TimeSlot` (D4); no overlap with a `PENDING` or `CONFIRMED` booking of the space (D5); duration ≤ `MAX_BOOKING_HOURS`; start within `ADVANCE_DAYS`; student's active bookings < `MAX_ACTIVE_BOOKINGS`; `attendeesCount` ≤ space capacity (D6, D10).

**Main Success Scenario** (space with approval mode `AUTO`)

| Step | Actor | Action |
|---|---|---|
| 1 | Student | Selects a space and a start and end date/time. |
| 2 | System | Checks availability of the interval (UC-04) and finds it available. |
| 3 | System | Displays the booking form. |
| 4 | Student | Enters the purpose and number of attendees and submits. |
| 5 | System | Reads the booking rules and validates the request against them. |
| 6 | System | Saves the booking with status `CONFIRMED` (the database re-checks overlap). |
| 7 | System | Notifies the student and records the action in the activity log. |
| 8 | System | Displays the booking confirmation. |

**Alternative Flows**

| ID | Condition | Flow |
|---|---|---|
| A1 | Space requires approval (at step 6) | System saves the booking as `PENDING` and notifies the responsible staff member. The student is told the request awaits approval. Staff reviews the request: **A1.1 approve** – status becomes `CONFIRMED` and the student is notified; **A1.2 reject** – status becomes `REJECTED` with a reason, the interval is freed and the student is notified. |
| A2 | Interval not available at step 2 | System displays "Interval not available"; the student selects another interval (step 1). |
| A3 | Student cancels while filling the form | No booking is stored; the use case ends. |

**Exception Flows**

| ID | Condition | Flow |
|---|---|---|
| E1 | A rule is violated at step 5 (too long, too far ahead, limit reached, too many attendees) | System displays the violated rule; no booking is stored; the student may correct the request. |
| E2 | Another student books the same interval first (database rejects the overlap at step 6) | System displays "Space was just booked by someone else"; no booking is stored. |
| E3 | Database or network failure | System displays an error; no partial booking is stored (the save is one transaction). |
| E4 | Session expired | The student signs in again; the request is not submitted. |
