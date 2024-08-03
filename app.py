import camp
import glob
import report
import pickle
import datetime
import threading
import logging
from config import *
from flask import Flask, render_template, request, redirect, url_for

log = logging.getLogger('werkzeug')


camping = camp.Camp.reuse()

app = Flask("ChurchCamp")

def days_c():
    """
    Return the days saved that have stats
    """
    l = []
    for file in glob.glob("./engine/*.stat"):
        name = file.split("/")[-1].removesuffix(".stat")
        d = datetime.datetime.strptime(name, "%d.%m.%Y")
        l.append(f"calendar-day-{d.strftime("%Y-%m-%d")}")

    return l

def convert_immutable_multidict_to_dict(immutable_multidict):
    """
    Convert an ImmutableMultiDict to a regular dictionary.
    Args:
       immutable_multidict (ImmutableMultiDict): The ImmutableMultiDict to convert.
    Returns:
        dict: The converted dictionary.
    """
    result = {}
    for key, value in immutable_multidict.items():
        if len(value) == 1:
            result[key] = value[0]
        else:
            result[key] = value
    return result

def round(num):
    return f"{num:.1f}"

@app.route("/")
@app.route("/index.html")
def index():
    return render_template("index.html", students_points = camping.get_top_by_class(NUMBER_OF_WINNER_BY_CLASS), stats = camping.stat(), round = round, is_day =False, days = days_c()) # Get a flexible Value

@app.route("/day/<date>")
@app.route("/day/<date>/")
def index_date(date):
    d = datetime.datetime.strptime(date, "%d.%m.%Y")

    if date == datetime.datetime.now().strftime("%d.%m.%Y"):
        return redirect(url_for('index'))
    
    day = f"calendar-day-{d.strftime("%Y-%m-%d")}"
    days = days_c()

    try:
        days.remove(day)
    except:
        pass

    try:
        with open(f"engine/{date}.stat", "rb") as s:
            stat = pickle.load(s)
    except FileNotFoundError:
        stat = {
            "total": 0,
            "new":0 ,
            "bigger": 0,
            "engaging": 0,
            "male_percentage": 0,
            "male_number": 0,
            "new_from_yesturday": 0,
            "today": 0,
            "point_mean": 0,
            "age_mean": 0
        }
    
    return render_template("index.html", students_points = camping.get_top_by_class(NUMBER_OF_WINNER_BY_CLASS), stats = stat, round = round, is_day = True, day = day, days = days) # Get a flexible Value

@app.route("/r/", methods=('GET', 'POST'))
def r():
    if request.method == 'POST':
        student_j = convert_immutable_multidict_to_dict(request.form)    
        id = camping.add_studant(student_j)
        camping.add_point(id, {"presence": True})
        return redirect(url_for('register'))
    return render_template("register.html")

@app.route("/register")
@app.route("/register/")
def register():
    return render_template("register.html")

@app.route("/studants")
@app.route("/studants/")
def studants():
    return render_template("students.html", students = camping.get_all(), classe = "Todos")

@app.route("/studants/<classe>")
@app.route("/studants/<classe>/")
def studants_by_class(classe):
    classe_obj: camp.Classes = camp.Classes[classe.upper()]
    return render_template("students.html", students = camping.get_all_from_classe(classe_obj), classe = camp.Classes.get_name(classe_obj))

@app.route("/report")
@app.route("/report/")
def reporting():
    threading.Thread(target=report_gen).start()
    return redirect(url_for('printing'))

@app.route("/printing")
@app.route("/printing/")
def printing():
    return render_template("printing.html")

def report_gen():
    for classe in camp.Classes._member_names_:
        classe_obj: camp.Classes = camp.Classes[classe.upper()]
        classe_name = camp.Classes.get_name(classe_obj)
        reporter = report.Report(camping.get_name_all_from_classe(classe_obj), classe_name)
        reporter.generate_report()

@app.route("/studant/<id>")
@app.route("/studant/<id>/")
def studant(id):
    studant = camping.get(id)

    if studant:
        points_of_day = []
        json =  studant.json()
        day = datetime.datetime.now().strftime("%d")
        try:
            points_of_day = json["days_points"][day]["points_details"].keys()
        except:
            pass
        return render_template("student.html", student = json, points_of_day = points_of_day, day = day)
    else:
        return render_template("student_not_found.html")

@app.route("/studant/<id>/point/", methods=('GET', 'POST'))
def studant_point(id):
    if request.method == 'POST':
        student_j = convert_immutable_multidict_to_dict(request.form) 
        camping.add_point(id, student_j)
        return redirect(url_for('studant', id=id))
    return render_template("student.html", student = studant.json())

if __name__ == "__main__":
    app.run("0.0.0.0", 5133)