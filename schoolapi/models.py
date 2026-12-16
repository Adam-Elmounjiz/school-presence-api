from datetime import datetime

DAYS = ["monday", "tuesday", "wednesday", "thursday", "friday", "saturday", "sunday"]


class Schedule:

    def __init__(self, day, arrival=None, departure=None):
        self.__day = day
        self.__arrival = arrival
        self.__departure = departure

    @property
    def day(self):
        return self.__day

    @property
    def arrival(self):
        return self.__arrival

    @property
    def departure(self):
        return self.__departure

    def is_open_at(self, hour):
        if self.__arrival is None or self.__departure is None:
            return False
        return self.__arrival <= hour < self.__departure


class Student:

    def __init__(self, id, firstname, lastname, schedules):
        self.__id = id
        self.__firstname = firstname
        self.__lastname = lastname
        self.__schedules = schedules

    @property
    def id(self):
        return self.__id

    @property
    def firstname(self):
        return self.__firstname

    @property
    def lastname(self):
        return self.__lastname

    @property
    def schedules(self):
        return self.__schedules

    def is_at_school(self, moment: datetime):
        schedule = self.__schedules[moment.weekday()]
        return schedule.is_open_at(moment.strftime("%H:%M"))


class School:

    def __init__(self, id, name):
        self.__id = id
        self.__name = name
        self.__students = []

    @property
    def id(self):
        return self.__id

    @property
    def name(self):
        return self.__name

    @property
    def students(self):
        return self.__students

    def add_student(self, student):
        self.__students.append(student)

    def students_in(self, moment: datetime):
        return [student for student in self.__students if student.is_at_school(moment)]

    def students_out(self, moment: datetime):
        return [student for student in self.__students if not student.is_at_school(moment)]
