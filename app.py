from flask import Flask, render_template, request, redirect, url_for
from flask_sqlalchemy import SQLAlchemy

app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///college.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
db = SQLAlchemy(app)

# -------------------- ASSOCIATION TABLE --------------------
registrations = db.Table('registrations',
    db.Column('student_id', db.Integer, db.ForeignKey('student.id')),
    db.Column('event_id', db.Integer, db.ForeignKey('event.id'))
)

# -------------------- MODELS --------------------
class Student(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(100), unique=True, nullable=False)
    events = db.relationship('Event', secondary=registrations, backref='students')

class Event(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    date = db.Column(db.String(20), nullable=False)

# -------------------- ROUTES --------------------
@app.route("/")
def home():
    events = Event.query.all()
    students = Student.query.all()
    return render_template("index.html", events=events, students=students)

@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        name = request.form["name"]
        email = request.form["email"]

        existing = Student.query.filter_by(email=email).first()
        if existing:
            return render_template("register.html", error="Email already registered!")

        student = Student(name=name, email=email)
        db.session.add(student)
        db.session.commit()
        return redirect(url_for("home"))

    return render_template("register.html")

@app.route("/add_event", methods=["GET", "POST"])
def add_event():
    if request.method == "POST":
        name = request.form["name"]
        date = request.form["date"]

        event = Event(name=name, date=date)
        db.session.add(event)
        db.session.commit()
        return redirect(url_for("home"))

    return render_template("add_event.html")

@app.route("/register_event", methods=["GET", "POST"])
def register_event():
    students = Student.query.all()
    events = Event.query.all()

    if request.method == "POST":
        student_id = request.form["student_id"]
        event_id = request.form["event_id"]

        student = Student.query.get(student_id)
        event = Event.query.get(event_id)

        if event not in student.events:
            student.events.append(event)
            db.session.commit()

        return redirect(url_for("home"))

    return render_template("register_event.html", students=students, events=events)

# -------------------- MAIN --------------------
if __name__ == "__main__":
    with app.app_context():
        db.create_all()
    print("🚀 Flask is starting...")
    app.run(debug=True)
