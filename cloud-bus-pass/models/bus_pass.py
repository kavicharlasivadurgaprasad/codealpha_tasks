from database.db import db


class BusPass(db.Model):
    __tablename__ = "bus_passes"

    id = db.Column(db.Integer, primary_key=True)

    pass_number = db.Column(
        db.String(50),
        unique=True,
        nullable=False
    )

    user_id = db.Column(
        db.Integer,
        db.ForeignKey("users.id"),
        nullable=False
    )

    application_id = db.Column(
        db.Integer,
        db.ForeignKey("applications.id"),
        unique=True,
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

    price = db.Column(
        db.Float,
        nullable=False
    )

    issue_date = db.Column(
        db.DateTime,
        server_default=db.func.now()
    )

    expiry_date = db.Column(
        db.DateTime,
        nullable=False
    )

    status = db.Column(
        db.String(20),
        default="ACTIVE"
    )
