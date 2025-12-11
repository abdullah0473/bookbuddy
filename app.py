from flask import Flask
from config import Config
from models import db
from blueprints.auth import auth_bp
from blueprints.services import services_bp
from blueprints.dashboard import dashboard_bp

def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)

    db.init_app(app)

    with app.app_context():
        db.create_all()

    app.register_blueprint(auth_bp)
    app.register_blueprint(services_bp)
    app.register_blueprint(dashboard_bp)

    return app

if __name__ == "__main__":
    create_app().run(debug=True)
