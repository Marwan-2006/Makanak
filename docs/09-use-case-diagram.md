# I. Use Case Diagram

Source file: [`diagrams/use-case.puml`](../diagrams/use-case.puml)

```plantuml
@startuml Makanak_Use_Case_Diagram
title Makanak – Use Case Diagram
left to right direction
skinparam packageStyle rectangle
skinparam shadowing false
skinparam usecase {
  BackgroundColor #F7FBFF
  BorderColor #2E5C8A
}

actor "Student" as Student
actor "University Staff" as Staff
actor "Administrator" as Admin

rectangle "Makanak – University Space Booking System" {

  ' ---- Main use cases ----
  usecase "Search Available Spaces" as UC01
  usecase "Book a Space" as UC02
  usecase "Manage Spaces" as UC03

  ' ---- Supporting use cases (Student) ----
  usecase "Check Availability" as UC04
  usecase "View Space Details" as UC05
  usecase "View My Bookings" as UC06
  usecase "Cancel Booking" as UC07

  ' ---- Supporting use cases (Staff) ----
  usecase "Set Availability Schedule" as UC08
  usecase "Manage Bookings" as UC09
  usecase "Approve or Reject Booking" as UC10

  ' ---- Administrator use cases ----
  usecase "Manage Users and Permissions" as UC11
  usecase "Manage System Settings" as UC12
  usecase "Monitor System Activity" as UC13
}

' ---- Actor associations ----
Student --> UC01
Student --> UC02
Student --> UC06

Staff --> UC03
Staff --> UC09

Admin --> UC11
Admin --> UC12
Admin --> UC13

' ---- <<include>> relationships ----
UC01 .> UC04 : <<include>>
UC02 .> UC04 : <<include>>

' ---- <<extend>> relationships ----
UC05 .> UC01 : <<extend>>
UC07 .> UC06 : <<extend>>
UC08 .> UC03 : <<extend>>
UC10 .> UC09 : <<extend>>
note on link : condition: {booking status = PENDING}

note as N1
  All use cases require the actor to be
  signed in (FR-01). Authentication is
  therefore a precondition, not a use case.
end note
@enduml
```

## Design explanation

**Main use cases (as required):** UC-01 Search Available Spaces, UC-02 Book a Space, UC-03 Manage Spaces.

| ID | Use case | Actor | Notes |
|---|---|---|---|
| UC-01 | Search Available Spaces | Student | Main use case |
| UC-02 | Book a Space | Student | Main use case |
| UC-03 | Manage Spaces | Staff | Main use case |
| UC-04 | Check Availability | (included) | Shared by UC-01 and UC-02 |
| UC-05 | View Space Details | (extends UC-01) | Optional step from the results |
| UC-06 | View My Bookings | Student | |
| UC-07 | Cancel Booking | (extends UC-06) | Optional step from the booking list |
| UC-08 | Set Availability Schedule | (extends UC-03) | Optional while adding or updating a space |
| UC-09 | Manage Bookings | Staff | View and cancel bookings of the staff member's spaces |
| UC-10 | Approve or Reject Booking | (extends UC-09) | Only when a booking is `PENDING` |
| UC-11 | Manage Users and Permissions | Administrator | Covers FR-02 and FR-03 |
| UC-12 | Manage System Settings | Administrator | FR-04 |
| UC-13 | Monitor System Activity | Administrator | FR-05 |

**Justification of relationships**
- `<<include>>` UC-01 → UC-04 and UC-02 → UC-04: both always check whether an interval is free, so the behaviour is factored into one mandatory shared use case.
- `<<extend>>` UC-05 → UC-01: opening a space's details is optional and happens only if the student chooses a result.
- `<<extend>>` UC-07 → UC-06: cancelling is an optional action taken from the booking list.
- `<<extend>>` UC-08 → UC-03: defining the schedule is an optional part of managing a space (a space is bookable only once it has time slots).
- `<<extend>>` UC-10 → UC-09: approval or rejection happens only when a booking is `PENDING`, which is the extension condition shown on the diagram.
- Login is not drawn: every use case requires a signed-in user (FR-01), so authentication is a precondition.
