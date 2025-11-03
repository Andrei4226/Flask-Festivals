# app.py
from flask import Flask
from flask_migrate import Migrate
from flask_wtf import CSRFProtect

from demo_flask_oracle_app.app import routes_blueprint
from demo_flask_oracle_app.app import user_routes_blueprint
from flask_migrate import Migrate
from app.models.database import db

def create_app():
    app = Flask(__name__)
    app.secret_key = 'supersecretkey'

    #app.config['SQLALCHEMY_DATABASE_URI'] = 'oracle+oracledb://TANASAA_BDSA_2024:STUD@193.226.34.57:1521/?service_name=orclpdb.docker.internal'
    app.config['SQLALCHEMY_DATABASE_URI'] = 'oracle+cx_oracle://TABIRAC_BDSA_2024:oracle@193.226.34.57:1521/?service_name=orclpdb.docker.internal'
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

    db.init_app(app)
    migrate = Migrate(app, db)

    csrf = CSRFProtect(app)

    app.register_blueprint(routes_blueprint)
    app.register_blueprint(user_routes_blueprint)

    return app
