from flask import Blueprint, render_template, request, redirect, url_for, flash
from sqlalchemy import or_
from flask_login import login_user, logout_user, login_required, current_user
from werkzeug.security import generate_password_hash, check_password_hash
from app import db
from app.services.eligibility import check_eligibility

main = Blueprint('main', __name__)


@main.route('/')
def home():
    return render_template('home.html')


@main.route('/explore')
def explore():

    from app.models import Scheme

    search = request.args.get('search', '').strip()
    category = request.args.get('category', '').strip()
    government_type = request.args.get('government_type', '').strip()

    query = Scheme.query.filter_by(status='Approved')

    if search:
        query = query.filter(
            or_(
                Scheme.scheme_name.ilike(f'%{search}%'),
                Scheme.department.ilike(f'%{search}%'),
                Scheme.description.ilike(f'%{search}%')
            )
        )

    if category:
        query = query.filter_by(category=category)

    if government_type:
        query = query.filter_by(government_type=government_type)

    schemes = query.order_by(Scheme.scheme_name.asc()).all()

    return render_template(
        'explore.html',
        schemes=schemes,
        search=search,
        selected_category=category,
        selected_government_type=government_type
    )
@main.route('/register', methods=['GET', 'POST'])
def register():

    from app.models import User

    if current_user.is_authenticated:
        return redirect(url_for('main.dashboard'))

    if request.method == 'POST':

        full_name = request.form.get('full_name', '').strip()
        email = request.form.get('email', '').strip().lower()
        phone = request.form.get('phone', '').strip()
        password = request.form.get('password', '')
        confirm_password = request.form.get('confirm_password', '')

        if not all([full_name, email, password, confirm_password]):
            flash('Please fill in all required fields.', 'danger')
            return redirect(url_for('main.register'))

        if password != confirm_password:
            flash('Passwords do not match!', 'danger')
            return redirect(url_for('main.register'))

        if len(password) < 8:
            flash('Password must contain at least 8 characters.', 'danger')
            return redirect(url_for('main.register'))

        existing_user = User.query.filter_by(email=email).first()

        if existing_user:
            flash('Email already registered!', 'danger')
            return redirect(url_for('main.register'))

        hashed_password = generate_password_hash(password)

        new_user = User(
            full_name=full_name,
            email=email,
            phone=phone,
            password=hashed_password,
            role='citizen'
        )

        try:
            db.session.add(new_user)
            db.session.commit()

            login_user(new_user)

            flash('Registration successful!', 'success')

            return redirect(url_for('main.dashboard'))

        except Exception:
            db.session.rollback()
            flash('Something went wrong. Please try again.', 'danger')

    return render_template('register.html')
@main.route('/login', methods=['GET', 'POST'])
def login():

    from app.models import User

    if current_user.is_authenticated:
        return redirect(url_for('main.dashboard'))

    if request.method == 'POST':

        email = request.form.get('email', '').strip().lower()
        password = request.form.get('password', '')

        user = User.query.filter_by(email=email).first()

        if user and check_password_hash(user.password, password):

            login_user(user)

            flash('Welcome back!', 'success')

            return redirect(url_for('main.dashboard'))

        flash('Invalid email or password!', 'danger')

    return render_template('login.html')
@main.route('/dashboard')
@login_required
def dashboard():

    return render_template('dashboard.html')
@main.route('/logout')
@login_required
def logout():

    logout_user()

    flash('You have been logged out.', 'success')

    return redirect(url_for('main.home'))
@main.route('/profile', methods=['GET', 'POST'])
@login_required
def profile():

    from app.models import CitizenProfile

    citizen_profile = CitizenProfile.query.filter_by(
        user_id=current_user.user_id
    ).first()

    if request.method == 'POST':

        age = request.form.get('age', type=int)
        annual_income = request.form.get('annual_income', type=float)

        if age is None or age < 0 or age > 120:
            flash('Please enter a valid age.', 'danger')
            return redirect(url_for('main.profile'))

        if annual_income is None or annual_income < 0:
            flash('Please enter a valid annual income.', 'danger')
            return redirect(url_for('main.profile'))

        if not citizen_profile:
            citizen_profile = CitizenProfile(
                user_id=current_user.user_id
            )

        citizen_profile.age = age
        citizen_profile.gender = request.form.get('gender')
        citizen_profile.state = request.form.get('state')
        citizen_profile.annual_income = annual_income
        citizen_profile.occupation = request.form.get('occupation')
        citizen_profile.education = request.form.get('education')
        citizen_profile.social_category = request.form.get('social_category')
        citizen_profile.disability_status = request.form.get('disability_status')
        citizen_profile.residence_type = request.form.get('residence_type')

        db.session.add(citizen_profile)
        db.session.commit()

        flash('Your profile has been saved successfully!', 'success')

        return redirect(url_for('main.dashboard'))

    return render_template(
        'profile.html',
        citizen_profile=citizen_profile
    )
@main.route('/eligible-schemes')
@login_required
def eligible_schemes():

    from app.models import Scheme, CitizenProfile

    # Get the logged-in citizen's profile
    profile = CitizenProfile.query.filter_by(
        user_id=current_user.user_id
    ).first()

    if not profile:
        flash(
            'Please complete your citizen profile first.',
            'warning'
        )
        return redirect(url_for('main.profile'))

    # Get all approved schemes
    schemes = Scheme.query.filter_by(status='Approved').all()

    results = []

    # Check eligibility for each scheme
    for scheme in schemes:

        result = check_eligibility(profile, scheme)

        results.append({
            'scheme': scheme,
            'status': result['status'],
            'reasons': result['reasons'],
            'missing_information': result['missing_information']
        })

    return render_template(
        'eligible_schemes.html',
        results=results
    )
@main.route('/track-enrollment/<int:scheme_id>', methods=['POST'])
@login_required
def track_enrollment(scheme_id):

    from app.models import Scheme, Enrollment

    scheme = db.session.get(Scheme, scheme_id)

    if not scheme or scheme.status != 'Approved':
        flash('Scheme not found or unavailable.', 'danger')
        return redirect(url_for('main.eligible_schemes'))

    status = request.form.get('enrollment_status')

    allowed_statuses = ['Applied', 'Enrolled', 'Pending', 'Rejected']

    if status not in allowed_statuses:
        flash('Invalid enrollment status.', 'danger')
        return redirect(url_for('main.eligible_schemes'))

    enrollment = Enrollment.query.filter_by(
        user_id=current_user.user_id,
        scheme_id=scheme_id
    ).first()

    if not enrollment:

        enrollment = Enrollment(
            user_id=current_user.user_id,
            scheme_id=scheme_id
        )

    enrollment.enrollment_status = status

    db.session.add(enrollment)
    db.session.commit()

    flash('Your scheme enrollment status has been updated!', 'success')

    return redirect(url_for('main.eligible_schemes'))