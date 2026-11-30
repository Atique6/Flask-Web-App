from . import db
from flask_login import UserMixin # This is just a custom class that we can inherit that will give our user object some things specific for our flask login.
                                  # flask_login is a module that helps with loggins users in
from sqlalchemy.sql import func


#class Note(db.Model):
    #id = db.Column(db.Integer, primary_key=True)
    #data = db.Column(db.String(10000))
    #date = db.Column(db.DateTime(timezone=True), default=func.now())
    #user_id = db.Column(db.Integer, db.ForeignKey('user.id'))


# defining a schema for our user table
class User(db.Model, UserMixin):
    id = db.Column(db.Integer, primary_key = True) # User ID is the primary key
    email = db.Column(db.String(150), unique = True) # The email must be unique (no two users can have the same email)
    password = db.Column(db.String(150))
    first_name = db.Column(db.String(150))
  # notes = db.relationship('Note')