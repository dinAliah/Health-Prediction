#importing frameworks
from flask import Flask, app
from flask_sqlalchemy import SQLAlchemy 
from flask_migrate import Migrate
from os import path 
from flask_login import LoginManager

db = SQLAlchemy()
DB_NAME = "database.db"
#defined function
def create_app():
    # minute 12 
    #create class name '__name__', used to locate the root path of the application
    app = Flask(__name__)

    #set configurations to secure the data stored in the user's session
    app.config['SECRET_KEY'] = 'hjshjhdjah kjshkjdhjs'

    app.config['SQLALCHEMY_DATABASE_URI'] = f'sqlite:///{DB_NAME}'
    db.init_app(app)

    
    #import and register bluprint
    ''' 
    import 'views' and 'auth' and registered  with Flask app.
    Blueprint help modularize the application and organize
    routes and views

    '''
    from.views import views 
    from .auth import auth
    app.register_blueprint(views, url_prefix='/')
    app.register_blueprint(auth, url_prefix='/')
 
    from .models import User, Note

    create_database(app) 

    login_manager = LoginManager()
    login_manager.login_view = "auth.login"
    login_manager.init_app(app)

    @login_manager.user_loader
    def load_user(user_id):
        return User.query.get(int(user_id))
    
    return app

def create_database(app):
    if not path.exists('website/' + DB_NAME):
        with app.app_context():
            db.create_all() 
        print('Created Database!')
