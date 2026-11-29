from flask import Flask
from flask_sqlalchemy import SQLAlchemy  # Using this for the database
from flask_login import LoginManager

db = SQLAlchemy()  # Define a new SQLAlchemy object
DB_NAME = "database.db"


def create_app():
    app = Flask(__name__)

    # Used to secure session cookies and verify their authenticity
    app.config['SECRET_KEY'] = 'HomeGrid'

    # Tells SQLAlchemy where the database is stored
    app.config['SQLALCHEMY_DATABASE_URI'] = f'sqlite:///{DB_NAME}'

    db.init_app(app)

    from .views import views
    from .auth import auth

    app.register_blueprint(views, url_prefix='/')
    app.register_blueprint(auth, url_prefix='/')

    # Loads models.py and defines our database schemas
    # before creating the database tables
    from .models import User

    create_database(app)

    # Set up Flask-Login
    login_manager = LoginManager()
    login_manager.login_view = 'auth.login'
    login_manager.init_app(app)

    # Retrieves the current user from the database using their ID
    @login_manager.user_loader
    def load_user(id):
        return db.session.get(User, int(id))

    # Return the configured Flask application
    return app


# Create the database tables if they do not already exist
def create_database(app):
    with app.app_context():
        db.create_all()