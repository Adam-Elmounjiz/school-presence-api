from dataclasses import dataclass, field


@dataclass
class DTOSchool:
    school_id: int
    name: str


@dataclass
class DTOSchedule:
    day: str
    arrival: str | None
    departure: str | None


@dataclass
class DTOStudent:
    student_id: int
    firstname: str
    lastname: str
    school_id: int
    schedule: list[DTOSchedule] = field(default_factory=list)


@dataclass
class DTOPresence:
    school_id: int
    date: str
    count: int
    students: list[DTOStudent] = field(default_factory=list)
