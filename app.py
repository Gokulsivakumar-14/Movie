from flask import Flask, request, jsonify
from flask_cors import CORS
from flask_sqlalchemy import SQLAlchemy
import os

app = Flask(__name__)
CORS(app)

# Setup MySQL database
app.config['SQLALCHEMY_DATABASE_URI'] = 'mysql+pymysql://root:gokul%402006@localhost/movieflix'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)

# Database Models
class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), unique=True, nullable=False)
    age = db.Column(db.Integer, nullable=False)
    dob = db.Column(db.String(20), nullable=False)
    email = db.Column(db.String(100), nullable=False)
    password = db.Column(db.String(100), nullable=False)
    saved_movies = db.relationship('SavedMovie', backref='user', lazy=True, cascade="all, delete-orphan")

class SavedMovie(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    movie_title = db.Column(db.String(200), nullable=False)

# Create tables
with app.app_context():
    db.create_all()

@app.route('/api/register', methods=['POST'])
def register():
    data = request.json
    if User.query.filter_by(name=data['name']).first():
        return jsonify({'error': 'Name already exists. Please choose another name.'}), 400
    
    new_user = User(
        name=data['name'],
        age=data['age'],
        dob=data['dob'],
        email=data['email'],
        password=data['password']
    )
    db.session.add(new_user)
    db.session.commit()
    
    return jsonify({
        'message': 'User registered successfully', 
        'user': {
            'id': new_user.id, 
            'name': new_user.name, 
            'age': new_user.age, 
            'dob': new_user.dob, 
            'email': new_user.email, 
            'password': new_user.password, 
            'savedMovies': []
        }
    })

@app.route('/api/login', methods=['POST'])
def login():
    data = request.json
    user = User.query.filter_by(name=data['name'], password=data['password']).first()
    if not user:
        return jsonify({'error': 'Login failed. Check your name and password.'}), 401
    
    saved_titles = [movie.movie_title for movie in user.saved_movies]
    
    return jsonify({
        'message': 'Login successful',
        'user': {
            'id': user.id,
            'name': user.name,
            'age': user.age,
            'dob': user.dob,
            'email': user.email,
            'password': user.password,
            'savedMovies': saved_titles
        }
    })

@app.route('/api/save_movie', methods=['POST'])
def save_movie():
    data = request.json
    movie_title = data['movie_title']
    user_id = data['user_id']
    
    if not SavedMovie.query.filter_by(user_id=user_id, movie_title=movie_title).first():
        new_save = SavedMovie(user_id=user_id, movie_title=movie_title)
        db.session.add(new_save)
        db.session.commit()
        return jsonify({'message': 'Movie saved'})
    return jsonify({'message': 'Already saved'})

@app.route('/api/remove_movie', methods=['POST'])
def remove_movie():
    data = request.json
    movie_title = data['movie_title']
    user_id = data['user_id']
    
    movie = SavedMovie.query.filter_by(user_id=user_id, movie_title=movie_title).first()
    if movie:
        db.session.delete(movie)
        db.session.commit()
        return jsonify({'message': 'Movie removed'})
    return jsonify({'message': 'Movie not found'})

if __name__ == '__main__':
    app.run(debug=True, port=5000)
