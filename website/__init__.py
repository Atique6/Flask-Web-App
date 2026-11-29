from flask import Flask
from flask_sqlalchemy import SQLAlchemy # using this for the data base
from os import path

db = SQLAlchemy() # define a new database
DB_NAME = "database.db"


def create_app():
    app = Flask(__name__)
    app.config['SECRET_KEY'] = 'HomeGrid' # this is going to encrypt or secure the cookies and session data related to our website.
    app.config['SQLALCHEMY_DATABASE_URI'] = f'sqlite:///{DB_NAME}' # This tells my program, sqlite or my SQL alchemy, where the database is stored.
    db.init_app(app)

    from.views import views
    from.auth import auth

    app.register_blueprint(views, url_prefix='/')
    app.register_blueprint(auth, url_prefix='/')

    from .models import User # This ensures that we load models.py, and that the file runs and defines our classes (schemas) before we initialize or create our database.

    create_database(app)

    return app # We have now created a flask pplication. We've initialized its secret key, and then we've returned it from this function. 

# creating our database
def create_database(app): # This checks if the database already exists, and if not then it will create it. 
    with app.app_context():
        if not path.exists(path.join(app.instance_path, DB_NAME)):
            db.create_all()
            print('Created Database!')