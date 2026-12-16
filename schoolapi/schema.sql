CREATE TABLE IF NOT EXISTS schools (school_id integer primary key autoincrement, name text not null);

CREATE TABLE IF NOT EXISTS students (student_id integer primary key autoincrement, firstname text not null, lastname text not null, school_id int not null references schools(school_id));

CREATE TABLE IF NOT EXISTS schedules (student_id int not null references students(student_id), day int not null, arrival text, departure text, primary key (student_id, day));
