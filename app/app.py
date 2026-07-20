from flask import Flask,render_template,request,redirect
import psycopg2
from flask import Flask, request, jsonify
from flask import Flask, request, jsonify, render_template
from flask_jwt_extended import JWTManager, create_access_token

app = Flask(__name__)

app.config["JWT_SECRET_KEY"] = "super-secret-key"
jwt = JWTManager(app)

conn=conn=psycopg2.connect(
    host="localhost",
    database="hemotrix",
    user="postgres",
    password="pass"
)

cur=conn.cursor()


form=[]

##-----------------main-------------------##
@app.route("/")
def index():
    return render_template("index.html",form=form)

##----------------blood type info url---------------------##

@app.route("/blood")
def blood():
    return render_template("blood.html")


##----------------------------------------------------------------##

##--------------request_blood----------------------------------##

@app.route("/request_blood", methods=['POST', 'GET'])
def request_blood():

    if request.method == "POST":
        print("post working")
        hospital_name = request.form["hospital_name"]
        contact_person = request.form["contact_person"]
        contact = request.form["contact_number"]
        email = request.form["email"]
        blood_group = request.form["blood_group"]
        units = request.form["units"]
        required_date = request.form["required_date"]
        purpose = request.form["purpose"]

        cur.execute("""
            INSERT INTO request_blood
            (hospital_name, contact_person, contact, email, blood_group, units, required_date, purpose)
            VALUES (%s,%s,%s,%s,%s,%s,%s,%s)
        """, (hospital_name, contact_person, contact, email, blood_group, units, required_date, purpose))
        
        conn.commit()  
        return redirect("/") 

    return render_template("request_blood.html")


##------------------doner----------------------------------------##

@app.route("/doner",methods=['POST','GET'])
def doner():
     if request.method == "POST":
        name = request.form["name"]
        age = request.form["age"]
        gender = request.form["gender"]
        blood_group = request.form["blood_group"]
        phone = request.form["phone"]
        email = request.form["email"]
        city = request.form["city"]
        last_donation = request.form["last_donation"]

        cur.execute("""
            INSERT INTO donor
            (name, age, gender, blood_group, phone, email, city, last_donation)
            VALUES (%s,%s,%s,%s,%s,%s,%s,%s)
        """, (name, age, gender, blood_group, phone, email, city, last_donation))

        conn.commit()

        redirect("/")

     return render_template("doner.html")




##--------------------------login-----------------------------##

@app.route("/login", methods=["GET", "POST"])
def login():

    if request.method == "POST":

        data = request.get_json(silent=True)

        if data:
            username = data.get("username", "").strip()
            password = data.get("password", "").strip()
        else:
            username = request.form.get("username", "").strip()
            password = request.form.get("password", "").strip()

        print("USERNAME:", username)
        print("PASSWORD:", password)

        if username == "admin" and password == "1234":
            access_token = create_access_token(identity=username)
            return jsonify({"access_token": access_token}), 200
        else:
            return jsonify({"message": "Invalid credentials"}), 401

    return render_template("login.html")

##-------------------------register-----------------------##

@app.route("/dashboard")
def dashboard():
    return render_template("dashboard.html")


if __name__=="__main__":
    app.run(debug=True)
