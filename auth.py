from flask import Blueprint, render_template, request, flash, redirect, url_for, g
from flask_migrate import current
from werkzeug.security import generate_password_hash, check_password_hash
from . import db
from .models import User, Note
from flask_login import login_user, login_required, logout_user, current_user
import numpy as np 
import pandas as pd
import pickle 


auth = Blueprint('auth', __name__)

#load your machine learning model
with open('diabetesPredictionFeatures.pkl', 'rb') as file:
    rf_model_tuned, scaler = pickle.load(file)

#associated with the root URl '/'
@auth.route('/')
def index():
    user = current_user if current_user.is_authenticated else None
    return render_template("index.html", user=user)

#Define routes within the Blueprint
# associated with the '/login' route
@auth.route('/login', methods=['GET', 'POST'])
def login(): 
    if request.method == 'POST':
        email = request.form.get('email')
        password = request.form.get('password1')

        user = User.query.filter_by(email=email).first()
        if user:
            print(f"User password hash: {user.password}")
            print(f"Entered password: {password}")   
            if user.password and password is not None and check_password_hash(user.password, password):
                flash('Logged in successfully!', category='success')
                login_user(user, remember=True)
                return redirect(url_for('views.home'))
            else:
                flash('Incorrect password, try again.', category='error')
        else:
            flash('Email does not exist.', category='error')

    return render_template("login.html", boolean = True, user=current_user)

# associated with the '/logout' route
@auth.route('/logout')
@login_required
def logout():
    logout_user()
    return redirect(url_for('auth.login'))

# associated with the '/sign-up' route
@auth.route('/sign-up', methods=['GET', 'POST'])
def sign_up():
    # to check either the HTTP request method is POST
    if request.method == 'POST':

        # retrieves the below from form fields
        email = request.form.get('email')
        first_name = request.form.get('firstName')
        password1 = request.form.get('password1')
        password2 = request.form.get('password2')

        user = User.query.filter_by(email=email).first()

        if user:
            flash('Email already eists.', category='error')
            
        # validation
        elif email is not None and len(email) < 4:
            # flash messages
            flash('Email must be greater than 4 character.', category='error')
            
        elif first_name is not None and len(first_name) < 2:
            # flash messages
            flash('First Name must be greater than 1 character.', category='error')
        elif not password1:
            #flash messages
            flash('Password cannot be empty.', category='error')
        elif password1 != password2:
            # flash messages
            flash('Passwords does not match.', category='error')
            
        elif password1 is not None and len(password1) < 7:
            # flash messages
            flash('Password must be at least 7 characters.', category='error')
            
        else: 
            #create a new instance of the 'User' model. assign to each attributes
            new_user = User()
            new_user.email = email
            new_user.first_name = first_name
            new_user.password = generate_password_hash(password1, method='pbkdf2:sha256')
            
            db.session.add(new_user)
            db.session.commit()
            login_user(new_user, remember=True)
            # flash messages
            flash('Account created!', category = 'success')

            #redirect to the homepage
            return redirect(url_for('views.home'))
            
    #displaying signup page
    return render_template("sign_up.html", user=current_user)


#associated with the '/home' route
@auth.route('/home')
def home():
    return redirect(url_for('views.home'))

#associated with the '/form' route
@auth.route('/form', methods=['GET'])
def form():
    return render_template('form.html', user=current_user)

#associated with the '/predict' route
@auth.route('/predict', methods=['POST'])
@login_required
def predict():

   #parse form data
    hbA1c = float(request.form['hbA1c'])
    glucose = float(request.form['glucose'])
    bmi = float(request.form['bmi'])
    age = int(request.form['age'])
    hypertension = int(request.form['hypertension'])

    # Check if the input values meet the constraints
    if age <= 0:
        flash('Age must be greater than 0.', category='error')
        return redirect(url_for('auth.form'))

    if not (10.99 <= bmi <= 60.00):
        flash('BMI must be between 10.99 and 60.00.', category='error')
        return redirect(url_for('auth.form'))

    if not (0 < hbA1c <= 20):
        flash('HbA1c level must be between 1 and 20.', category='error')
        return redirect(url_for('auth.form'))

    if not (70 <= glucose <= 600):
        flash('Glucose level must be between 70 and 600.', category='error')
        return redirect(url_for('auth.form'))

    #preprocessing input data
    X_input = np.array([[hbA1c, glucose, bmi, age, hypertension]])
    X_input_scaled =scaler.transform(X_input)

    #Make predictions
    prediction = rf_model_tuned.predict(X_input_scaled)

    # create a new note to save in the database
    note_data = f"Prediction Result: {'Positive' if prediction[0] == 1 else 'Negative'}\n"
    note_data += f"HbA1c Level: {hbA1c}\n"
    note_data += f"Glucose Level: {glucose}\n"
    note_data += f"BMI: {bmi}\n"
    note_data += f"Age: {age}\n"
    note_data += f"Hypertension: {'Yes' if hypertension == 1 else 'No'}\n"

    new_note = Note(data=note_data, user_id=current_user.id)
    db.session.add(new_note)
    db.session.commit()

    # Fetch all notes including the newly added one
    all_notes = Note.query.filter_by(user_id=current_user.id).all()

    #render template with prediction result
    return render_template('prediction_result.html', prediction=prediction[0], note_data=note_data, user=current_user)