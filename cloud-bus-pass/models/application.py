from database.db import db


class Application(db.Model):
    __tablename__ = "applications"

    id = db.Column(db.Integer, primary_key=True)

    user_id = db.Column(
        db.Integer,
        db.ForeignKey("users.id"),
        nullable=False
    )

    route_id = db.Column(
        db.Integer,
        db.ForeignKey("routes.id"),
        nullable=False
    )

    pass_type_id = db.Column(
        db.Integer,
        db.ForeignKey("pass_types.id"),
        nullable=False
    )

    price = db.Column(db.Float, nullable=False)

    status = db.Column(
        db.String(20),
        default="PENDING"
    )

    application_date = db.Column(
        db.DateTime,
        server_default=db.func.now()
    )
