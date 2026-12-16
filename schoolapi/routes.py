from dataclasses import asdict

from flask import Blueprint, abort, request

from .dtomodels import DTOSchool
from .service import ServiceSchool

bp = Blueprint('school', __name__, url_prefix='/school')


def build_school_json(school: DTOSchool):
    school_json = asdict(school)
    school_id = school.school_id
    school_json["resources"] = [
        {
            "uri": f"{school_id}",
            "url": f"/school/{school_id}",
            "method": "GET"
        },
        {
            "uri": "student",
            "url": f"/school/{school_id}/student",
            "method": "POST"
        },
        {
            "uri": "in",
            "url": f"/school/{school_id}/in",
            "method": "GET"
        },
        {
            "uri": "out",
            "url": f"/school/{school_id}/out",
            "method": "GET"
        }
    ]
    return school_json


def get_json_body():
    body = request.get_json(silent=True)
    if not isinstance(body, dict):
        abort(400, description="request body must be a JSON object")
    return body


def get_text_field(body, name):
    value = body.get(name)
    if not isinstance(value, str) or not value.strip():
        abort(400, description=f"{name} is required")
    return value.strip()


@bp.post('')
def create_school():
    body = get_json_body()
    name = get_text_field(body, "name")
    school = ServiceSchool.create_school(name)
    return build_school_json(school), 201, {"Location": f"/school/{school.school_id}"}


@bp.get('/<int:school_id>')
def get_school(school_id):
    school = ServiceSchool.get_school(school_id)
    if school is None:
        abort(404)
    return build_school_json(school)


@bp.post('/<int:school_id>/student')
def create_student(school_id):
    body = get_json_body()
    firstname = get_text_field(body, "firstname")
    lastname = get_text_field(body, "lastname")
    try:
        student = ServiceSchool.create_student(school_id, firstname, lastname, body.get("schedule"))
    except ValueError as error:
        abort(400, description=str(error))
    if student is None:
        abort(404)
    return asdict(student), 201


@bp.get('/<int:school_id>/in')
def get_students_in(school_id):
    presence = ServiceSchool.get_presence(school_id, inside=True)
    if presence is None:
        abort(404)
    return asdict(presence)


@bp.get('/<int:school_id>/out')
def get_students_out(school_id):
    presence = ServiceSchool.get_presence(school_id, inside=False)
    if presence is None:
        abort(404)
    return asdict(presence)
