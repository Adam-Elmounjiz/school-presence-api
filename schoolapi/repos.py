from .db import get_db
from .models import DAYS, Schedule, School, Student


class ReposSchool:

    @classmethod
    def create_school(cls, name) -> int:
        db = get_db()
        cursor = db.cursor()
        result = cursor.execute('INSERT INTO schools (name) VALUES (?) RETURNING school_id', (name,))
        raw_id = result.fetchone()
        db.commit()
        return raw_id[0]

    @classmethod
    def get_school(cls, school_id) -> School | None:
        db = get_db()
        cursor = db.cursor()
        raw = cursor.execute('SELECT school_id, name FROM schools WHERE school_id = ?', (school_id,)).fetchone()
        if raw is None:
            return None
        school = School(raw[0], raw[1])
        for student in cls.get_students(school_id):
            school.add_student(student)
        return school

    @classmethod
    def get_students(cls, school_id) -> list[Student]:
        db = get_db()
        cursor = db.cursor()
        raws = cursor.execute(
            'SELECT student_id, firstname, lastname FROM students WHERE school_id = ?', (school_id,)
        ).fetchall()
        students = []
        for raw in raws:
            schedules_raw = cursor.execute(
                'SELECT day, arrival, departure FROM schedules WHERE student_id = ? ORDER BY day', (raw[0],)
            ).fetchall()
            schedules = [Schedule(DAYS[s[0]], s[1], s[2]) for s in schedules_raw]
            students.append(Student(raw[0], raw[1], raw[2], schedules))
        return students

    @classmethod
    def create_student(cls, school_id, firstname, lastname, schedules: list[Schedule]) -> int:
        db = get_db()
        cursor = db.cursor()
        result = cursor.execute(
            'INSERT INTO students (firstname, lastname, school_id) VALUES (?,?,?) RETURNING student_id',
            (firstname, lastname, school_id)
        )
        student_id = result.fetchone()[0]
        for schedule in schedules:
            cursor.execute(
                'INSERT INTO schedules (student_id, day, arrival, departure) VALUES (?,?,?,?)',
                (student_id, DAYS.index(schedule.day), schedule.arrival, schedule.departure)
            )
        db.commit()
        return student_id
