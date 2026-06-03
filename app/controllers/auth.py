
from flask import Flask, render_template, request, redirect,flash, url_for, session
from app.controllers.base_controller import BaseController
from app.modal.user import User

class AuthController(BaseController):

    def __init__(self):
        self.user_model = User()

    def login(self):
        if self.is_logged_in():
            return redirect(url_for("auth.dashboard"))
        if request.method == "POST":
            email, password = self.get_form_data("email", "password")
            password = request.form.get("password", "")
            if not email or not password:
                flash("Email and password are required.", "danger")
                return render_template("login.html")
            user_data = self.user_model.find_by("email", email)
            if user_data:
                user = User.from_db(user_data)
                if user.check_password(password):
                    session["user_id"] = user_data["id"]
                    session["user_name"] = user_data["name"]
                    session["role"] = user_data["role"]
                    return self.flash_and_redirect(
                        "Login successful!", "success", "auth.dashboard"
                    )
            flash("Invalid email or password.", "danger")
        return render_template("login.html")
    
    def home(self):
        #logic to get data

        product = [
            {"name": "mobile", "price": 4000, "manufacture" : 2026},
            {"name": "mobile", "price": 4000, "manufacture" : 2026},
            {"name": "mobile", "price": 4000, "manufacture" : 2026},
            {"name": "mobile", "price": 4000, "manufacture" : 2026},
            {"name": "mobile", "price": 4000, "manufacture" : 2026}
        ]

    def register(self):
        if self.is_logged_in():
            return redirect(url_for("auth.dashboard"))

        if request.method == "POST":
            name, email = self.get_form_data("name", "email")
            password = request.form.get("password", "")

            # Validation
            if not name or not email or not password:
                flash("All fields are required.", "danger")
                return render_template("register.html")

            if len(name) > 100:
                flash("Name must be under 100 characters.", "danger")
                return render_template("register.html")

            if len(password) < 6:
                flash("Password must be at least 6 characters.", "danger")
                return render_template("register.html")

            # Create a new User object and check email
            new_user = User(name=name, email=email, password=password, role="user")

            if new_user.email_exists():
                flash("Email already exists.", "danger")
                return redirect(url_for("auth.register"))

            # Save to database
            new_user.save()
            return self.flash_and_redirect(
                "Registration successful! Please login.", "success", "auth.login"
            )

        return render_template("register.html")
    
    # ------------------------------------------------------------
    def dashboard(self):
        users = self.user_model.find_all()
        print(users)
        return render_template("dashboard.html", users = users)
    
    def logout(self):
        session.clear()
        return self.flash_and_redirect(
            "logged out successfully.", "success", "auth.login"
        )
    
    def editUsers(self,id):
        user_data = self.user_model.find_by_id(id)
        user_obj = User.from_db(user_data)
        if request.method == "POST":
            name, email = self.get_form_data("name","email")
            password = request.form.get("password", "")
            user_obj.name = name
            user_obj.email = email
            update_password = False
            if password:
                user_obj.set_password(password)
                update_password = True
            user_obj.update(user_id=id, update_password =update_password)
            return redirect(url_for("auth.dashboard"))
        
        return render_template("edit_user.html", user = user_data)
    
    def deleteUser(self, id):
        if request.method == "POST":
            self.user_model.delete_by_id(id)

        return redirect(url_for("auth.dashboard"))
    