from flask import Flask, jsonify, request
from database import db
from flask_login import LoginManager, login_user, current_user, logout_user, login_required

from models.user import User

app = Flask(__name__)
app.config['SECRET_KEY'] = "my_secret_key"
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///database.db'

login_manager = LoginManager()
db.init_app(app)
login_manager.init_app(app)

@login_manager.user_loader
def load_user(user_id):
  return User.query.get(int(user_id))

@app.route("/login", methods=["POST"])
def login():
  # Implement your login logic here
  data = request.get_json()
  username = data.get("username")
  password = data.get("password")

  if username and password:
    user = User.query.filter_by(username=username).first()
    if user and user.password == password:
      login_user(user)
      print(f"User {current_user.username} logged in successfully. {current_user.is_authenticated}")
      return jsonify({"message": "Login successful"}), 200

  return jsonify({"message": "Invalid username or password"}), 401

@app.route("/logout", methods=["GET"])
@login_required
def logout():
  logout_user()
  return jsonify({"message": "Logged out successfully"}), 200

@app.route("/user", methods=["POST"])
@login_required
def create_user():
  data = request.get_json()
  username = data.get("username")
  password = data.get("password")

  if User.query.filter_by(username=username).first():
    return jsonify({"message": "Username already exists"}), 409

  if username and password:
    new_user = User(username=username, password=password)
    db.session.add(new_user)
    db.session.commit()

    return jsonify({"message": "User created successfully"}), 201
  return jsonify({"message": "Username and password are required"}), 401

@app.route("/user/<int:user_id>", methods=["GET"])
@login_required
def get_user(user_id):
  user = User.query.get(user_id)
  if user:
    return jsonify({"id": user.id, "username": user.username}), 200
  return jsonify({"message": "User not found"}), 404

@app.route("/user/<int:user_id>", methods=["PUT"])
@login_required
def update_user(user_id):
  user = User.query.get(user_id)
  if not user:
    return jsonify({"message": "User not found"}), 404

  data = request.get_json()
  username = data.get("username")
  password = data.get("password")

  if username:
    user.username = username
  if password:
    user.password = password

  db.session.commit()
  return jsonify({"message": "User updated successfully"}), 200

@app.route("/user/<int:user_id>", methods=["DELETE"])
@login_required
def delete_user(user_id):
  user = User.query.get(user_id)
  if user.id != current_user.id:
    return jsonify({"message": "You are not authorized to delete this user"}), 403
  
  if not user:
    return jsonify({"message": "User not found"}), 404

  db.session.delete(user)
  db.session.commit()
  return jsonify({"message": "User deleted successfully"}), 200

if __name__ == "__main__":
  app.run(debug=True)