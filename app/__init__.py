# app/__init__.py
import os

from flask import Flask

from demo_flask_oracle_app.app.data_routes import upload_routes_blueprint
from demo_flask_oracle_app.app.models.database import db
from demo_flask_oracle_app.app.routes import routes_blueprint
from demo_flask_oracle_app.app.models.models import *
from demo_flask_oracle_app.app.user_routes import user_routes_blueprint


def create_app():
    app = Flask(__name__)
    app.config['SQLALCHEMY_DATABASE_URI'] = 'oracle+oracledb://TABIRAC_BDSA_2024:oracle@193.226.34.57:1521/?service_name=orclpdb.docker.internal'
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
    app.config['SECRET_KEY'] = 'STUD'

    app.config['UPLOAD_FOLDER'] = 'uploads'  # Folder pentru incarcarea fisierului in directorul proiectului
    app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16 MB

    # Ne asiguram ca folderul uploads exista
    os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)
    db.init_app(app)
    app.register_blueprint(routes_blueprint)
    app.register_blueprint(user_routes_blueprint)
    app.register_blueprint(upload_routes_blueprint)

    with app.app_context():
        db.create_all()

    return app
