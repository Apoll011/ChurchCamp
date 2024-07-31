from flask import Flask, render_template

app = Flask("ChurchCamp")

@app.route("/")
@app.route("/index.html")
def index():
    return render_template("index.html")

@app.route("/<page>")
@app.route("/<page>/")
def page(page):
    return render_template(page)


@app.route("/register")
@app.route("/register/")
def register():
    return render_template("register.html")

@app.route("/studants")
@app.route("/studants/")
def studants():
    return render_template("studants.html")

app.run("0.0.0.0", 5133)