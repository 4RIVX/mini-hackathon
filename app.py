from flask import Flask, render_template, request, redirect
from pymongo import MongoClient
from datetime import datetime

app = Flask(__name__)

# MongoDB Connection
client = MongoClient("mongodb+srv://Arivumathi-S:arivu12344@arivumathi-s.ctyuqal.mongodb.net/todo")
db = client["blood_donation_db"]
donors_col = db["donors"]
inventory_col = db["inventory"]
camps_col = db["camps"]

# ---------- Dummy Email Function ----------
def send_dummy_reminder(name, email):
    print(f"[REMINDER] Dear {name} ({email}), you can donate blood again!")

# ---------- Routes ----------
@app.route("/")
def home():
    return render_template("index.html")

@app.route("/donors", methods=["GET", "POST"])
def donors():
    if request.method == "POST":
        donor = {
            "name": request.form["name"],
            "email": request.form["email"],
            "blood_group": request.form["blood_group"],
            "last_donation": request.form["last_donation"]
        }
        donors_col.insert_one(donor)
        return redirect("/donors")
    donors_list = list(donors_col.find())
    return render_template("donors.html", donors=donors_list)

@app.route("/inventory", methods=["GET", "POST"])
def inventory():
    if request.method == "POST":
        blood_group = request.form["blood_group"]
        units = int(request.form["units"])
        inventory_col.update_one(
            {"blood_group": blood_group},
            {"$inc": {"units": units}},
            upsert=True
        )
        return redirect("/inventory")
    stock = list(inventory_col.find())
    return render_template("inventory.html", stock=stock)

@app.route("/schedule", methods=["GET", "POST"])
def schedule():
    if request.method == "POST":
        camp = {
            "date": request.form["date"],
            "venue": request.form["venue"],
            "organizer": request.form["organizer"]
        }
        camps_col.insert_one(camp)
        return redirect("/schedule")
    camp_list = list(camps_col.find())
    return render_template("schedule.html", camps=camp_list)

@app.route("/search", methods=["GET", "POST"])
def search():
    donors_list = []
    if request.method == "POST":
        blood_group = request.form["blood_group"]
        donors_list = list(donors_col.find({"blood_group": blood_group}))
    return render_template("search.html", donors=donors_list)

@app.route("/reminder")
def reminder():
    donors_list = list(donors_col.find())
    for donor in donors_list:
        last_date = datetime.strptime(donor["last_donation"], "%Y-%m-%d")
        days_since = (datetime.now() - last_date).days
        if days_since >= 90:  # Can donate every 3 months
            send_dummy_reminder(donor["name"], donor["email"])
    return "Reminders sent in terminal."

if __name__ == "__main__":
    app.run(debug=True)
