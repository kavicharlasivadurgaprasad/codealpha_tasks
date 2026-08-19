from flask import Flask, render_template, request, redirect, url_for
from flask_login import (
    LoginManager,
    login_user,
    logout_user,
    login_required,
    current_user
)
import qrcode

from config import Config
from database.db import db


login_manager = LoginManager()


def create_app():

    app = Flask(__name__)
    app.config.from_object(Config)

    # Initialize database
    db.init_app(app)

    # Initialize Flask-Login
    login_manager.init_app(app)
    login_manager.login_view = "login"

    # Import models
    from models.user import User
    from models.route import Route
    from models.pass_type import PassType
    from models.application import Application
    from models.bus_pass import BusPass
    # Load logged-in user
    @login_manager.user_loader
    def load_user(user_id):

        return db.session.get(User, int(user_id))


    # ==================================================
    # HOME
    # ==================================================

    @app.route("/")
    def home():

        return """
        <h1>Cloud-Based Bus Pass Management System</h1>

        <p>Application is running successfully!</p>

        <a href="/register">Register</a>
        <br>
        <a href="/login">Login</a>
        """


    # ==================================================
    # REGISTER
    # ==================================================

    @app.route("/register", methods=["GET", "POST"])
    def register():

        if request.method == "POST":

            name = request.form["name"]
            email = request.form["email"]
            phone = request.form["phone"]
            password = request.form["password"]

            existing_user = User.query.filter_by(
                email=email
            ).first()

            if existing_user:

                return "Email already registered."

            user = User(
                name=name,
                email=email,
                phone=phone,
                role="USER"
            )

            user.set_password(password)

            db.session.add(user)
            db.session.commit()

            return redirect(
                url_for("login")
            )

        return render_template(
            "register.html"
        )


    # ==================================================
    # LOGIN
    # ==================================================

    @app.route("/login", methods=["GET", "POST"])
    def login():

        if request.method == "POST":

            email = request.form["email"]
            password = request.form["password"]

            user = User.query.filter_by(
                email=email
            ).first()

            if user and user.check_password(password):

                login_user(user)

                # Send admin to admin dashboard
                if user.role == "ADMIN":

                    return redirect(
                        url_for("admin_dashboard")
                    )

                # Normal user
                return redirect(
                    url_for("dashboard")
                )

            return "Invalid email or password."

        return render_template(
            "login.html"
        )


    # ==================================================
    # USER DASHBOARD
    # ==================================================

    @app.route("/dashboard")
    @login_required
    def dashboard():

        return render_template(
            "dashboard.html",
            user=current_user
        )


    # ==================================================
    # LOGOUT
    # ==================================================

    @app.route("/logout")
    @login_required
    def logout():

        logout_user()

        return redirect(
            url_for("login")
        )


    # ==================================================
    # VIEW BUS ROUTES
    # ==================================================

    @app.route("/routes")
    @login_required
    def routes():

        routes = Route.query.filter_by(
            status="ACTIVE"
        ).all()

        return render_template(
            "routes.html",
            routes=routes
        )


    # ==================================================
    # VIEW PASS TYPES
    # ==================================================

    @app.route("/pass-types")
    @login_required
    def pass_types():

        pass_types = PassType.query.filter_by(
            status="ACTIVE"
        ).all()

        return render_template(
            "pass_types.html",
            pass_types=pass_types
        )


    # ==================================================
    # APPLY FOR BUS PASS
    # ==================================================

    @app.route(
        "/apply-pass",
        methods=["GET", "POST"]
    )
    @login_required
    def apply_pass():

        routes = Route.query.filter_by(
            status="ACTIVE"
        ).all()

        pass_types = PassType.query.filter_by(
            status="ACTIVE"
        ).all()

        if request.method == "POST":

            route_id = request.form["route_id"]

            pass_type_id = request.form[
                "pass_type_id"
            ]

            route = db.session.get(
                Route,
                int(route_id)
            )

            pass_type = db.session.get(
                PassType,
                int(pass_type_id)
            )

            if not route or not pass_type:

                return "Invalid route or pass type."

            # Price is taken from the database.
            # We do not trust a price from the browser.

            price = pass_type.price

            application = Application(
                user_id=current_user.id,
                route_id=route.id,
                pass_type_id=pass_type.id,
                price=price,
                status="PENDING"
            )

            db.session.add(application)
            db.session.commit()

            return """
            <h2>Bus pass application submitted successfully.</h2>

            <a href="/dashboard">
                Back to Dashboard
            </a>
            """

        return render_template(
            "apply_pass.html",
            routes=routes,
            pass_types=pass_types
        )


    # ==================================================
    # ADMIN DASHBOARD
    # ==================================================

    @app.route("/admin")
    @login_required
    def admin_dashboard():

        if current_user.role != "ADMIN":

            return """
            <h2>Access Denied</h2>
            <p>Admin privileges are required.</p>
            <a href="/dashboard">Back to Dashboard</a>
            """

        applications = Application.query.filter_by(
            status="PENDING"
        ).all()

        return render_template(
            "admin_dashboard.html",
            applications=applications
        )


    # ==================================================
    # APPROVE APPLICATION
    # ==================================================

    @app.route(
        "/admin/application/<int:application_id>/approve"
    )
    @login_required
    def approve_application(application_id):

        if current_user.role != "ADMIN":

            return """
            <h2>Access Denied</h2>
            <p>Admin privileges are required.</p>
            """

        application = db.session.get(
            Application,
            application_id
        )

        if not application:

            return "Application not found."

        if application.status != "PENDING":

            return "Application has already been processed."

        # Approve the application
        application.status = "APPROVED"

        # Get the selected pass type
        pass_type = db.session.get(
            PassType,
            application.pass_type_id
        )

        if not pass_type:

            return "Pass type not found."

        # Import required modules
        from datetime import datetime, timedelta
        import uuid

        # Calculate expiry date
        expiry_date = (
            datetime.utcnow()
            + timedelta(days=pass_type.duration_days)
        )

        # Generate unique bus pass number
        pass_number = (
            "BP-"
            + uuid.uuid4().hex[:10].upper()
        )

        # Create digital bus pass
        bus_pass = BusPass(
            pass_number=pass_number,
            user_id=application.user_id,
            application_id=application.id,
            route_id=application.route_id,
            pass_type_id=application.pass_type_id,
            price=application.price,
            expiry_date=expiry_date,
            status="ACTIVE"
        )

        db.session.add(bus_pass)

        # Generate QR code
        qr_data = (
             "http://127.0.0.1:5000/verify-pass/"
             + pass_number
        )

        qr = qrcode.make(qr_data)

        qr_path = (
            "static/qrcodes/"
            + pass_number
            + ".png"
        )

        qr.save(qr_path)

        # Save everything to database
        db.session.commit()

        return redirect(
            url_for("admin_dashboard")
        )


    # ==================================================
    # REJECT APPLICATION
    # ==================================================

    @app.route(
        "/admin/application/<int:application_id>/reject"
    )
    @login_required
    def reject_application(application_id):

        if current_user.role != "ADMIN":

            return """
            <h2>Access Denied</h2>
            <p>Admin privileges are required.</p>
            """


        application = db.session.get(
            Application,
            application_id
        )


        if not application:

            return "Application not found."


        if application.status != "PENDING":

            return "Application has already been processed."


        application.status = "REJECTED"

        db.session.commit()


        return redirect(
            url_for("admin_dashboard")
        )

    # ==================================================
    # MY BUS PASS
    # ==================================================

    @app.route("/my-pass")
    @login_required
    def my_pass():

        bus_pass = BusPass.query.filter_by(
            user_id=current_user.id,
            status="ACTIVE"
        ).order_by(
            BusPass.id.desc()
        ).first()

        if not bus_pass:

            return render_template(
                "my_pass.html",
                bus_pass=None
            )

        route = db.session.get(
            Route,
            bus_pass.route_id
        )

        pass_type = db.session.get(
            PassType,
            bus_pass.pass_type_id
        )

        return render_template(
            "my_pass.html",
            bus_pass=bus_pass,
            route=route,
            pass_type=pass_type
        )
    # ==================================================
    # VERIFY BUS PASS
    # ==================================================

    @app.route("/verify-pass/<pass_number>")
    def verify_pass(pass_number):

        bus_pass = BusPass.query.filter_by(
            pass_number=pass_number
        ).first()

        if not bus_pass:

            return render_template(
                "verify_pass.html",
                bus_pass=None,
                valid=False
            )

        from datetime import datetime

        # Check whether pass is active
        if bus_pass.status != "ACTIVE":

            return render_template(
                "verify_pass.html",
                bus_pass=bus_pass,
                valid=False
            )

        # Check expiry date
        if bus_pass.expiry_date < datetime.utcnow():

            bus_pass.status = "EXPIRED"

            db.session.commit()

            return render_template(
                "verify_pass.html",
                bus_pass=bus_pass,
                valid=False
            )

        # Pass is valid
        route = db.session.get(
            Route,
            bus_pass.route_id
        )

        pass_type = db.session.get(
            PassType,
            bus_pass.pass_type_id
        )

        return render_template(
            "verify_pass.html",
            bus_pass=bus_pass,
            route=route,
            pass_type=pass_type,
            valid=True
        )

    return app


# ======================================================
# CREATE APPLICATION
# ======================================================

app = create_app()


# ======================================================
# RUN APPLICATION
# ======================================================

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)
