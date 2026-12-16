import pytest

from schoolapi import create_app

DAYS = ["monday", "tuesday", "wednesday", "thursday", "friday", "saturday", "sunday"]


@pytest.fixture
def app(tmp_path):
    app = create_app({
        'TESTING': True,
        'DATABASE': str(tmp_path / 'test.db')
    })
    yield app


@pytest.fixture
def client(app):
    return app.test_client()


@pytest.fixture
def school_id(client):
    response = client.post('/school', json={"name": "EPSI Paris"})
    return response.json["school_id"]


def build_schedule(arrival="08:30", departure="17:00"):
    schedule = []
    for day in DAYS:
        if day in ("saturday", "sunday"):
            schedule.append({"day": day, "arrival": None, "departure": None})
        else:
            schedule.append({"day": day, "arrival": arrival, "departure": departure})
    return schedule
