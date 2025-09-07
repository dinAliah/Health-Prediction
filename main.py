# importing package
from website import create_app
 
 #create a Flask app instancec
app = create_app()
app.static_url_path = '/static'

#it will start the Flask development server with debugging enabled
if __name__ == '__main__':
    app.run(debug=True)