# import (Flask==classname) (flash is used for send messages to frontend) (redirect and url_for used to goto the page)
from flask import Flask,render_template,request,redirect,url_for,flash
import pickle
import os

from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager, UserMixin, login_user, login_required, logout_user, current_user
from werkzeug.security import generate_password_hash, check_password_hash


# creating object for Flask class that is app
app=Flask(__name__)


# Flask app setup
app.config['SECRET_KEY'] = 'xyz'  # Replace with a strong key  For hashing the password
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///users.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False


# DB and Login manager
db = SQLAlchemy(app)
login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = 'login'


# User model
# defining the table structure
class User(UserMixin, db.Model):
    id = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.String(150), unique=True, nullable=False)
    password = db.Column(db.String(150), nullable=False)


# Load user
@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))



# Step 1 : Load all the saved model
with open("models/salary_rf_model.pkl","rb")as f:
    rf_model=pickle.load(f)
with open("models/lb_job_title.pkl","rb")as f:
    lb_job=pickle.load(f)    

# Step 2 : Defining the function
def predict_salary(age=34.0,gender='Male',education='PhD',job_title='Software Engineer',experience=5.0):
    lst=[]
    #Age
    lst=lst+[age]
    #Gender it is Mapping and in String
    if gender=='Female':
        lst=lst+[0]
    elif gender=='Male':
        lst=lst+[1]
    elif gender=='Other':
        lst=lst+[2]
    #Education 
    if education=="Bachelor's Degree":
        lst=lst+[0]
    elif education=="Bachelor's":
        lst=lst+[0]
    elif education=="High School":
        lst=lst+[1]
    elif education=="Master's Degree":
        lst=lst+[2]
    elif education=="Master's":
        lst=lst+[2]
    elif education=="PhD":
        lst=lst+[3]
    elif education=="phD":
        lst=lst+[3]

    #Job Title
    job_title=lb_job.transform([job_title])
    lst=lst+list(job_title)

    #Experience
    lst=lst+[experience]
    #Print List
    print(lst)
    result=rf_model.predict([lst])
    return result[0]



@app.route('/') #end point
@login_required
def index():
    return render_template('index.html')


# Register
@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        email = request.form['email']
        password = request.form['password']

        # Check if user exists
        user = User.query.filter_by(email=email).first()
        if user:
            flash('Email already registered.', 'warning')
            return redirect(url_for('register'))

        # Create new user
        new_user = User(email=email, password=generate_password_hash(password, method='pbkdf2:sha256'))

        db.session.add(new_user)
        db.session.commit()

        flash('Registration successful! Please login.', 'success')
        return redirect(url_for('login'))

    return render_template('register.html')


# Login
@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email = request.form['email']
        password = request.form['password']

        user = User.query.filter_by(email=email).first()
        if user and check_password_hash(user.password, password):
            login_user(user)
            flash('Logged in successfully!', 'success')
            return redirect(url_for('index'))  #add this index instead of home
        else:
            flash('Invalid email or password', 'danger')
            return redirect(url_for('login'))  #added this

    return render_template('login.html')


# Logout
@app.route('/logout')
@login_required
def logout():
    logout_user()
    flash('Logged out successfully.', 'info')
    return redirect(url_for('login'))




@app.route('/predict',methods=['GET','POST']) #end point
@login_required
def predict():
    if request.method=='POST':
        age=int(request.form.get('age')) #converting to integer 'age' is fetched from the predict.html name=age 
        gender=request.form.get('gender')
        education=request.form.get('education')
        job_title=request.form.get('job_title')
        experience=request.form.get('experience')

        # Cross checking whether it is fetching the data or not
        print(age,gender,education,job_title,experience)

        result=predict_salary(age,gender,education,job_title,experience)
        print(result)
        return render_template('predict.html',prediction=result)

    return render_template('predict.html')



if __name__=='__main__':
    # it is used to create the users database if it is created it will not create again or else it will create
    with app.app_context():
        if not os.path.exists('users.db'):
            db.create_all()
    app.run(debug=True,port=5000)  #bydefault the port will 5000