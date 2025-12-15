from dataclasses import dataclass

@dataclass
class Course:
    id: int | None
    name: str
    town: str
    booking_url: str | None = None

@dataclass
class TeeTime:
    id: int | None
    course_id: int
    date: str
    time: str
    players: int
    status: str = "open"
    notes: str = ""
    