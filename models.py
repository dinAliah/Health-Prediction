from . import db 
from flask_login import UserMixin 
from sqlalchemy.sql import func

class Note(db.Model):

    #primary key
    id = db.Column(db.Integer, primary_key=True)
    data = db.Column(db.String(10000))
    date = db.Column(db.DateTime(timezone=True), server_default=func.now())

    #foreign key
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'))

    def __init__(self, data, user_id):
        self.data = data
        self.user_id = user_id


class User(db.Model, UserMixin):
    id = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.String(150), unique=True, nullable=False)
    password = db.Column(db.String(150), nullable=False)
    first_name = db.Column(db.String(150), nullable=False)
    notes = db.relationship('Note')