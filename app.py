from flask import Flask, render_template, request, redirect, url_for, session
import numpy as np
import pickle
import mysql.connector
from mysql.connector import Error
from os import getenv
import os
from dotenv import load_dotenv

load_dotenv()

app = Flask(__name__)
app.secret_key = os.getenv("FLASK_SECRET_KEY")

# ---------------- MYSQL CONNECTION ----------------
import pymysql

def get_db_connection():
    return pymysql.connect(
        host=os.getenv("MYSQL_HOST"),
        user=os.getenv("MYSQL_USER"),
        password=os.getenv("MYSQL_PASSWORD"),
        database=os.getenv("MYSQL_DATABASE"),
        cursorclass=pymysql.cursors.DictCursor  # easier to use
    )
# ---------------- LOAD ML MODEL ----------------
with open("modal/PCOSS.pkl", "rb") as f:
    loaded_model = pickle.load(f)


# ---------------- HOME PAGE ----------------
@app.route("/home")
def home():
    if "user" in session:
        return render_template("index.html", user=session["user"])
    else:
        return redirect(url_for("index"))


# ---------------- LOGIN/SIGNUP PAGE ----------------
@app.route("/")
def index():
    return render_template("index_main.html")


# ---------------- SIGNUP ----------------
@app.route("/signup", methods=["GET", "POST"])
def signup():
    if request.method == "POST":
        username = request.form["username"]
        email = request.form["email"]
        password = request.form["password"]
        confirm = request.form["confirm"]

        if password != confirm:
            return "Passwords do not match! <a href='/'>Go back</a>"

        try:
            conn = get_db_connection()
            cursor = conn.cursor()

            # Check if user already exists
            cursor.execute("SELECT * FROM users WHERE username=%s OR email=%s", (username, email))
            existing = cursor.fetchone()
            if existing:
                return "User already exists! <a href='/'>Go back</a>"

            # Insert new user
            cursor.execute("INSERT INTO users (username, email, password) VALUES (%s, %s, %s)",
                           (username, email, password))
            conn.commit()
            cursor.close()
            conn.close()

            session["user"] = username
            return redirect(url_for("home"))

        except Error as e:
            return f"Database error: {e}"

    return redirect(url_for("index"))


# ---------------- SIGNIN ----------------
@app.route("/signin", methods=["POST"])
def signin():
    username = request.form["username"]
    password = request.form["password"]

    try:
        conn = get_db_connection()
        cursor = conn.cursor()

        cursor.execute("SELECT * FROM users WHERE username=%s AND password=%s", (username, password))
        user = cursor.fetchone()

        cursor.close()
        conn.close()

        if user:
            session["user"] = username
            return redirect(url_for("home"))
        else:
            return "Invalid login! <a href='/'>Try again</a>"

    except Error as e:
        return f"Database error: {e}"


# ---------------- LOGOUT ----------------
@app.route("/logout")
def logout():
    session.pop("user", None)
    return redirect(url_for("index"))


# ---------------- EXISTING ROUTES ----------------
@app.route("/test")
def test():
    return render_template("test.html")

@app.route("/remedy")
def remedy():
    return render_template("remedy.html")

@app.route("/result", methods=["POST", "GET"])
def result():
    age = int(request.form['Age (yrs)'])
    bmi = float(request.form['BMI'])
    cycle = int(request.form['Cycle(R/I)'])
    cycles = int(request.form['Cycle length(days)'])
    marriage = int(request.form['Marraige Status (Yrs)'])
    pregnant = int(request.form['Pregnant(Y/N)'])
    abortions = int(request.form['No. of aborptions'])
    waist = float(request.form['Waist:Hip Ratio'])
    tsh = float(request.form['TSH (mIU/L)'])
    prl = float(request.form['PRL(ng/mL)'])
    vitd = float(request.form['Vit D3 (ng/mL)'])
    rbs = float(request.form['RBS(mg/dl)'])
    weight = int(request.form['Weight gain(Y/N)'])
    hairs = int(request.form['hair growth(Y/N)'])
    skin = int(request.form['Skin darkening (Y/N)'])
    hair = int(request.form['Hair loss(Y/N)'])
    pimples = int(request.form['Pimples(Y/N)'])
    food = int(request.form['Fast food (Y/N)'])
    exercise = int(request.form['Reg.Exercise(Y/N)'])

    form_array = np.array(
        [[age, bmi, cycle, cycles, marriage, pregnant, abortions, waist,
          tsh, prl, vitd, rbs, weight, hairs, skin, hair,
          pimples, food, exercise]])

    output = loaded_model.predict(form_array)
    print(output)
    if output == 1:
        return render_template("pcos.html")
    else:
        return render_template("nopcos.html")


if __name__ == "__main__":
    app.run(debug=True)
