import re
from datetime import datetime

from .dtomodels import DTOPresence, DTOSchedule, DTOSchool, DTOStudent
from .models import DAYS, Schedule, Student
from .repos import ReposSchool

HOUR_FORMAT = re.compile(r'^([01]\d|2[0-3]):[0-5]\d$')


class ServiceSchool:

    @classmethod
    def current_time(cls) -> datetime:
        return datetime.now()

    @classmethod
    def __transform_student_into_dto(cls, student: Student, school_id) -> DTOStudent:
        schedule = [DTOSchedule(s.day, s.arrival, s.departure) for s in student.schedules]
        return DTOStudent(student.id, student.firstname, student.lastname, school_id, schedule)

    @classmethod
    def __build_schedules(cls, schedule_json) -> list[Schedule]:
        if not isinstance(schedule_json, list) or len(schedule_json) != 7:
            raise ValueError("schedule must contain 7 days")
        schedules = {}
        for item in schedule_json:
            day = item.get("day")
            arrival = item.get("arrival")
            departure = item.get("departure")
            if day not in DAYS or day in schedules:
                raise ValueError(f"invalid or duplicated day: {day}")
            if (arrival is None) != (departure is None):
                raise ValueError(f"{day}: arrival and departure must both be set or both be null")
            if arrival is not None:
                if not HOUR_FORMAT.match(arrival) or not HOUR_FORMAT.match(departure):
                    raise ValueError(f"{day}: hours must use the HH:MM format")
                if arrival >= departure:
                    raise ValueError(f"{day}: arrival must be before departure")
            schedules[day] = Schedule(day, arrival, departure)
        return [schedules[day] for day in DAYS]

    @classmethod
    def create_school(cls, name) -> DTOSchool:
        school_id = ReposSchool.create_school(name)
        return DTOSchool(school_id, name)

    @classmethod
    def get_school(cls, school_id) -> DTOSchool | None:
        school = ReposSchool.get_school(school_id)
        if school is None:
            return None
        return DTOSchool(school.id, school.name)

    @classmethod
    def create_student(cls, school_id, firstname, lastname, schedule_json) -> DTOStudent | None:
        if ReposSchool.get_school(school_id) is None:
            return None
        schedules = cls.__build_schedules(schedule_json)
        student_id = ReposSchool.create_student(school_id, firstname, lastname, schedules)
        student = Student(student_id, firstname, lastname, schedules)
        return cls.__transform_student_into_dto(student, school_id)

    @classmethod
    def get_presence(cls, school_id, inside: bool) -> DTOPresence | None:
        school = ReposSchool.get_school(school_id)
        if school is None:
            return None
        moment = cls.current_time()
        students = school.students_in(moment) if inside else school.students_out(moment)
        dto_students = [cls.__transform_student_into_dto(s, school_id) for s in students]
        return DTOPresence(school_id, moment.strftime("%Y-%m-%dT%H:%M:%S"), len(dto_students), dto_students)
