from datetime import datetime

from schoolapi.service import ServiceSchool

from .conftest import build_schedule


def test_create_school(client):
    response = client.post('/school', json={"name": "EPSI Paris"})
    assert response.status_code == 201
    assert response.json["name"] == "EPSI Paris"
    assert response.headers["Location"] == f"/school/{response.json['school_id']}"


def test_create_school_without_name(client):
    response = client.post('/school', json={})
    assert response.status_code == 400


def test_get_unknown_school(client):
    response = client.get('/school/999')
    assert response.status_code == 404


def test_create_student(client, school_id):
    body = {"firstname": "Adam", "lastname": "Elmounjiz", "schedule": build_schedule()}
    response = client.post(f'/school/{school_id}/student', json=body)
    assert response.status_code == 201
    assert response.json["firstname"] == "Adam"
    assert len(response.json["schedule"]) == 7


def test_create_student_in_unknown_school(client):
    body = {"firstname": "Adam", "lastname": "Elmounjiz", "schedule": build_schedule()}
    response = client.post('/school/999/student', json=body)
    assert response.status_code == 404


def test_create_student_with_6_days(client, school_id):
    body = {"firstname": "Adam", "lastname": "Elmounjiz", "schedule": build_schedule()[:6]}
    response = client.post(f'/school/{school_id}/student', json=body)
    assert response.status_code == 400


def test_create_student_with_departure_before_arrival(client, school_id):
    body = {"firstname": "Adam", "lastname": "Elmounjiz", "schedule": build_schedule("18:00", "09:00")}
    response = client.post(f'/school/{school_id}/student', json=body)
    assert response.status_code == 400


def test_students_in_and_out(client, school_id, monkeypatch):
    client.post(f'/school/{school_id}/student',
                json={"firstname": "Matin", "lastname": "Test", "schedule": build_schedule("08:00", "12:00")})
    client.post(f'/school/{school_id}/student',
                json={"firstname": "Aprem", "lastname": "Test", "schedule": build_schedule("13:00", "18:00")})

    monkeypatch.setattr(ServiceSchool, "current_time", lambda: datetime(2026, 12, 14, 10, 0))

    response_in = client.get(f'/school/{school_id}/in')
    response_out = client.get(f'/school/{school_id}/out')

    assert response_in.status_code == 200
    assert response_in.json["count"] == 1
    assert response_in.json["students"][0]["firstname"] == "Matin"
    assert response_out.json["count"] == 1
    assert response_out.json["students"][0]["firstname"] == "Aprem"


def test_departure_hour_means_out(client, school_id, monkeypatch):
    client.post(f'/school/{school_id}/student',
                json={"firstname": "Matin", "lastname": "Test", "schedule": build_schedule("08:00", "12:00")})

    monkeypatch.setattr(ServiceSchool, "current_time", lambda: datetime(2026, 12, 14, 12, 0))

    assert client.get(f'/school/{school_id}/in').json["count"] == 0
    assert client.get(f'/school/{school_id}/out').json["count"] == 1


def test_nobody_in_on_sunday(client, school_id, monkeypatch):
    client.post(f'/school/{school_id}/student',
                json={"firstname": "Adam", "lastname": "Elmounjiz", "schedule": build_schedule()})

    monkeypatch.setattr(ServiceSchool, "current_time", lambda: datetime(2026, 12, 20, 10, 0))

    assert client.get(f'/school/{school_id}/in').json["count"] == 0
    assert client.get(f'/school/{school_id}/out').json["count"] == 1


def test_presence_of_unknown_school(client):
    assert client.get('/school/999/in').status_code == 404
    assert client.get('/school/999/out').status_code == 404
