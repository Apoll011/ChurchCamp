import camp
from flask import Flask, render_template

camping = camp.Camp()

camping.add_studant({"name": "Tiago Bernardo", "age": "16"})
camping.add_studant({"name": "Eber Rodrigues", "age": "16"})
camping.add_studant({"name": "Zayen", "age": "7"})
camping.add_studant({"name": "Roger", "age": "10"})

tiago = camping.search_by_name("Tiago")[0]

camping.add_point(tiago, {"book": True, "presence": True})

eber = camping.search_by_name("Eber")[0]

camping.add_point(eber, {"book": True, "presence": True})

zayen = camping.search_by_name("Zayen")[0]

camping.add_point(zayen, {"book": False, "presence": True})

app = Flask("ChurchCamp")

@app.route("/")
@app.route("/index.html")
def index():
    return render_template("index.html", students_points = camping.get_by_scores(3))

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

@app.route("/studant/<id>")
@app.route("/studant/<id>/")
def studant(id):
    studant = camping.get(id)
    if studant:
        return render_template("student.html", student = studant.json())
    else:
        return "Not Found"

app.run("0.0.0.0", 5133)