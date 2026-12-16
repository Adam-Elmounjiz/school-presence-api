import os

from flask import Flask

from .db import close_db, init_db
from .routes import bp


def create_app(testconfig=None):
    app = Flask(__name__)
    app.config['DATABASE'] = './db/schoolapi.db'

    if testconfig:
        app.config.from_mapping(testconfig)

    os.makedirs(os.path.dirname(app.config['DATABASE']), exist_ok=True)

    app.register_blueprint(bp)
    app.teardown_appcontext(close_db)

    with app.app_context():
        init_db()

    @app.get('/')
    def index():
        return {
            "resources": [
                {
                    "uri": "school",
                    "url": "/school",
                    "method": "POST"
                }
            ]
        }

    @app.errorhandler(404)
    def resource_not_found(error):
        return {"error": "resource not found"}, 404

    @app.errorhandler(400)
    def bad_request(error):
        return {"error": error.description}, 400

    return app
