# M. Class Diagram

Source file: [`diagrams/class.puml`](../diagrams/class.puml)

```plantuml
@startuml Makanak_Class_Diagram
title Makanak – Class Diagram
skinparam shadowing false
skinparam classAttributeIconSize 0
skinparam classBackgroundColor #F7FBFF
skinparam classBorderColor #2E5C8A
hide empty members

enum UserRole {
  STUDENT
  STAFF
  ADMIN
}
enum SpaceType {
  STUDY_ROOM
  MEETING_ROOM
  COMPUTER_LAB
  ACTIVITY_ROOM
  HALL
}
enum ApprovalMode {
  AUTO
  REQUIRES_APPROVAL
}
enum BookingStatus {
  PENDING
  CONFIRMED
  REJECTED
  CANCELLED
}
enum DayOfWeek {
  MONDAY
  TUESDAY
  WEDNESDAY
  THURSDAY
  FRIDAY
  SATURDAY
  SUNDAY
}

abstract class User {
  - userId : int
  - universityId : String
  - fullName : String
  - email : String
  - passwordHash : String
  - role : UserRole
  - isActive : boolean
  - createdAt : DateTime
  + login(universityId : String, password : String) : boolean
  + logout() : void
  + changePassword(oldPassword : String, newPassword : String) : boolean
  + viewNotifications() : List<Notification>
}

class Student {
  - faculty : String
  - academicYear : int
  + searchSpaces(criteria : SearchCriteria) : List<Space>
  + bookSpace(space : Space, start : DateTime, end : DateTime, purpose : String, attendeesCount : int) : Booking
  + viewMyBookings() : List<Booking>
  + cancelBooking(booking : Booking, reason : String) : boolean
}

class Staff {
  - department : String
  - jobTitle : String
  + addSpace(space : Space) : Space
  + updateSpace(space : Space) : void
  + deactivateSpace(space : Space) : void
  + setAvailability(space : Space, slot : TimeSlot) : TimeSlot
  + viewSpaceBookings(space : Space) : List<Booking>
  + approveBooking(booking : Booking) : void
  + rejectBooking(booking : Booking, reason : String) : void
  + cancelBooking(booking : Booking, reason : String) : void
}

class Administrator {
  + createUser(user : User) : User
  + updateUser(user : User) : void
  + assignRole(user : User, role : UserRole) : void
  + assignSpaceToStaff(space : Space, staff : Staff) : void
  + updateSetting(key : String, value : String) : void
  + viewActivityLog(filter : String) : List<ActivityLog>
}

class Campus {
  - campusId : int
  - name : String
  - city : String
  - address : String
  + getSpaces() : List<Space>
}

class Space {
  - spaceId : int
  - name : String
  - spaceType : SpaceType
  - building : String
  - floorNumber : int
  - capacity : int
  - facilities : String
  - approvalMode : ApprovalMode
  - isActive : boolean
  + {static} findAvailable(criteria : SearchCriteria) : List<Space>
  + isAvailable(start : DateTime, end : DateTime) : boolean
  + getTimeSlots(day : DayOfWeek) : List<TimeSlot>
  + getBookingsOn(date : Date) : List<Booking>
  + requiresApproval() : boolean
  + deactivate() : void
}

class TimeSlot {
  - slotId : int
  - dayOfWeek : DayOfWeek
  - openTime : Time
  - closeTime : Time
  + covers(start : DateTime, end : DateTime) : boolean
}

class Booking {
  - bookingId : int
  - startDateTime : DateTime
  - endDateTime : DateTime
  - purpose : String
  - attendeesCount : int
  - status : BookingStatus
  - createdAt : DateTime
  - decidedAt : DateTime
  - cancelledAt : DateTime
  - statusReason : String
  + {static} create(student : Student, space : Space, start : DateTime, end : DateTime, purpose : String, attendeesCount : int) : Booking
  + validateRules(rules : Map<String,String>) : boolean
  + overlaps(start : DateTime, end : DateTime) : boolean
  + confirm() : void
  + markPending() : void
  + approve(staff : Staff) : void
  + reject(staff : Staff, reason : String) : void
  + cancel(reason : String) : void
}

class Notification {
  - notificationId : int
  - message : String
  - isRead : boolean
  - createdAt : DateTime
  + {static} create(recipient : User, booking : Booking, message : String) : Notification
  + markAsRead() : void
}

class ActivityLog {
  - logId : int
  - action : String
  - entityType : String
  - entityId : int
  - details : String
  - createdAt : DateTime
  + {static} record(user : User, action : String, entityType : String, entityId : int, details : String) : ActivityLog
}

class SystemSetting {
  - settingKey : String
  - settingValue : String
  - description : String
  - updatedAt : DateTime
  + {static} getBookingRules() : Map<String,String>
  + update(value : String, admin : Administrator) : void
}

class SearchCriteria <<datatype>> {
  - spaceType : SpaceType
  - minCapacity : int
  - building : String
  - date : Date
  - fromTime : Time
  - toTime : Time
  + validate() : boolean
}

User <|-- Student
User <|-- Staff
User <|-- Administrator

Campus "1" -- "0..*" Space : hosts >
Staff "1" -- "0..*" Space : is responsible for >
Space "1" *-- "0..*" TimeSlot : has >
Student "1" -- "0..*" Booking : makes >
Space "1" -- "0..*" Booking : is reserved by >
Staff "0..1" -- "0..*" Booking : decides >
User "1" -- "0..*" Notification : receives >
Booking "0..1" -- "0..*" Notification : triggers >
User "0..1" -- "0..*" ActivityLog : performs >
Administrator "0..1" -- "0..*" SystemSetting : updates >

Student ..> SearchCriteria : uses
Space ..> SearchCriteria : uses

note right of Booking
  Rules (from SystemSetting):
  MAX_BOOKING_HOURS, ADVANCE_DAYS,
  MAX_ACTIVE_BOOKINGS, CANCEL_DEADLINE_HOURS.
  Invariant: no two PENDING/CONFIRMED
  bookings of one Space may overlap.
end note
@enduml
```

## Design decisions
- `User` is abstract; `Student`, `Staff` and `Administrator` inherit from it. A `role` attribute is kept so the database can store the role directly.
- `Space` has exactly one responsible `Staff` member (D7) and belongs to one `Campus`.
- `TimeSlot` is a composition of `Space` (a slot cannot exist without its space) and models weekly availability (D3).
- `Booking` links one `Student` to one `Space`, which resolves the many-to-many relationship between students and spaces. It optionally records the deciding `Staff` member.
- `SearchCriteria` is a small data type used by the search operations; it has no database table.
- `Notification`, `ActivityLog` and `SystemSetting` support FR-12, FR-05 and FR-04 respectively.
- Rules from `SystemSetting` (D6) are applied inside `Booking.validateRules`, and the no-overlap invariant (D5) is also enforced by the database.

## Multiplicities summary

| Relationship | Multiplicity |
|---|---|
| Campus – Space | 1 to 0..* |
| Staff – Space (responsible for) | 1 to 0..* |
| Space – TimeSlot | 1 to 0..* (composition) |
| Student – Booking | 1 to 0..* |
| Space – Booking | 1 to 0..* |
| Staff – Booking (decides) | 0..1 to 0..* |
| User – Notification | 1 to 0..* |
| Booking – Notification | 0..1 to 0..* |
| User – ActivityLog | 0..1 to 0..* |
| Administrator – SystemSetting | 0..1 to 0..* |
