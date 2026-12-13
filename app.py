
from flask import Flask, abort ,redirect, render_template, request, session, flash
from werkzeug.security import generate_password_hash, check_password_hash
import secrets
import db
import logging


app = Flask(__name__)
app.secret_key = secrets.token_hex(16)

# Security Logging and Monitoring Failures (5)
#logging.basicConfig(level=logging.WARNING, format="%(asctime)s - %(levelname)s - %(message)s")


def require_login():
    if "user_id" not in session:
        #logging.warning("Unauthorized access attempt to a route.")
        abort(403)

@app.route("/")
def index():
    if "user_id" not in session:
        return render_template("index.html", items=[])

    items = db.query("SELECT * FROM items WHERE user_id = ?", [session["user_id"]])
    return render_template("index.html", items=items)

@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "GET":
        return render_template("register.html")
    username = request.form["username"]
    password = request.form["password1"]
    # Indetification and Authentication Failures (4)
    # This block accepts weak passwords for example "1234" or "password" etc".
    # We can fix this simply by adding a check for length.
    if not username or not password: 
        flash("Username and password are required.")
        return redirect("/register")
    # Fix: if len(password) < 15:
        #flash("Password must be at least 15 characters long.")
        #return redirect("/register")
    db.execute(
        "INSERT INTO users (username, password) VALUES (?, ?)",
        # Cryptographic Failures (2)
        # The password here should be hashed before storing it in the database.
        # To fix this we can use the generate_password_hash_function that is imported from werkzeug.security.
        [username, password] # Fix: [username, generate_password_hash(password)]   
    )
    return redirect("/")

@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "GET":
        return render_template("login.html")
    username = request.form["username"]
    password = request.form["password"]
    user = db.query("SELECT id, username, password FROM users WHERE username = ?", [username])
    # Cryptographic Failures (2)
    # The password should be checked using the check_password_hash function.
    if user and user[0]["password"] == password: # Fix: if user and check_password_hash(user[0]["password"], password):
        session["user_id"] = user[0]["id"]
        session["username"] = user[0]["username"]
        return redirect("/")
    flash("Check username or password")
    #logging.warning("Failed login attempt")
    return redirect("/login")

@app.route("/logout")
def logout():
    session.clear()
    return redirect("/")

@app.route("/add", methods=["GET", "POST"])
def add_item():
    require_login()
    if request.method == "GET":
        return render_template("add.html")
    item = request.form["item"]
    description = request.form["description"]
    if not item or len(item) > 100 or len (description) > 500:
        flash("Invalid item or description.")
        return redirect("/add")
    # Injection (3)
    # Parameterized queries should be used here.
    # Otherwise SQL code can be injected into the database.
    db.execute(
    f"""
    INSERT INTO items (user_id, item, description) 
    VALUES ({session["user_id"]}, '{item}', '{description}') 
    """) # Fix db.execute(
            #"INSERT INTO items (user_id, item, description) VALUES (?, ?, ?)",
            #[session["user_id"], item, description],
            #)

    return redirect("/")

#(1) Broken acces control
# Here the user can delete any item with item_id. The function does not check if the item belongs to the person.
# To fix this, it should be checked if the item belongs to the user before deleting it. If not, no row is deleted. 
@app.route("/delete/<int:item_id>", methods=["POST"])
def delete_item(item_id):
    require_login()
    db.execute(
        "DELETE FROM items WHERE id = ?",
        [item_id]
    ) # Fix: # db.execute(
            #"DELETE FROM items WHERE id = ? AND user_id = ?",
            #[item_id, session["user_id"]]
        #)
    return redirect("/")

if __name__ == "__main__":
    app.run()
