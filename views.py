#importing Blueprint
from flask import Blueprint, render_template, request, flash, jsonify
from flask_login import login_required, current_user
from sqlalchemy import all_
from .models import Note, User
from . import db
import json

#to ensure that Flask knows where to look for templates
views = Blueprint('views', __name__)

#Define a route within the Blueprint
@views.route('/home', methods=['GET', 'POST'])
@login_required
def home():
    if request.method == 'POST':
        note = request.form.get('note')

        if note is not None and len(note) < 1:
            flash('Note is too short!', category='error')
        else:
            
            new_note = Note(data=note, user_id=current_user.id)
            db.session.add(new_note)
            db.session.commit()
            flash('Note Added!', category='success')

    #fetch all users from the database
    all_users = User.query.all()

    #fetch all notes from the database
    all_notes = Note.query.filter_by(user_id=current_user.id).all()

    return render_template("home.html", user=current_user, users=all_users, notes=all_notes)

@views.route('/delete-note', methods=['POST'])

def delete_note():
    note = json.loads(request.data)
    noteId = note['noteId']
    note = Note.query.get(noteId)
    if note:
        if note.user_id == current_user.id: 
            db.session.delete(note)
            db.session.commit()
            flash('Note Deleted!', category='success')
    
    #fetch all notes after delection
    all_notes = Note.query.filter_by(user_id=current_user.id).all()
    return jsonify({})