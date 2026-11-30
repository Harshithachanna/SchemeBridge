from app import db


class Scheme(db.Model):

    __tablename__ = 'schemes'

    scheme_id = db.Column(db.Integer, primary_key=True)

    scheme_name = db.Column(db.String(200), nullable=False)

    department = db.Column(db.String(200))

    category = db.Column(db.String(100))

    government_type = db.Column(db.String(50))

    state = db.Column(db.String(100))

    description = db.Column(db.Text)

    benefits = db.Column(db.Text)

    min_age = db.Column(db.Integer)

    max_age = db.Column(db.Integer)

    max_income = db.Column(db.Float)

    occupation = db.Column(db.String(100))

    education = db.Column(db.String(100))

    category_requirement = db.Column(db.String(100))

    documents = db.Column(db.Text)

    official_url = db.Column(db.String(500))

    status = db.Column(db.String(50), default='Pending')
from app import db
from flask_login import UserMixin


class User(UserMixin, db.Model):

    __tablename__ = 'users'

    user_id = db.Column(db.Integer, primary_key=True)

    full_name = db.Column(db.String(150), nullable=False)

    email = db.Column(db.String(150), unique=True, nullable=False)

    password = db.Column(db.String(255), nullable=False)

    phone = db.Column(db.String(15))

    role = db.Column(db.String(30), default='citizen')

    created_at = db.Column(
        db.DateTime,
        server_default=db.func.current_timestamp()
    )

    def get_id(self):
        return str(self.user_id)
class CitizenProfile(db.Model):

    __tablename__ = 'citizen_profiles'

    profile_id = db.Column(db.Integer, primary_key=True)

    user_id = db.Column(
        db.Integer,
        db.ForeignKey('users.user_id'),
        unique=True,
        nullable=False
    )

    age = db.Column(db.Integer)
    gender = db.Column(db.String(30))
    state = db.Column(db.String(100))
    annual_income = db.Column(db.Float)
    occupation = db.Column(db.String(100))
    education = db.Column(db.String(100))
    social_category = db.Column(db.String(50))
    disability_status = db.Column(db.String(20))
    residence_type = db.Column(db.String(30))

    user = db.relationship(
        'User',
        backref=db.backref('profile', uselist=False)
    )
class Enrollment(db.Model):

    __tablename__ = 'enrollments'

    enrollment_id = db.Column(db.Integer, primary_key=True)

    user_id = db.Column(
        db.Integer,
        db.ForeignKey('users.user_id'),
        nullable=False
    )

    scheme_id = db.Column(
        db.Integer,
        db.ForeignKey('schemes.scheme_id'),
        nullable=False
    )

    enrollment_status = db.Column(
        db.String(50),
        default='Not Applied'
    )

    application_date = db.Column(
        db.Date,
        nullable=True
    )

    notes = db.Column(db.Text)

    created_at = db.Column(
        db.DateTime,
        server_default=db.func.current_timestamp()
    )

    __table_args__ = (
        db.UniqueConstraint(
            'user_id',
            'scheme_id',
            name='unique_user_scheme'
        ),
    )

    user = db.relationship('User', backref='enrollments')

    scheme = db.relationship('Scheme', backref='enrollments')