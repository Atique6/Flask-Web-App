from flask import Blueprint, render_template, request, flash, redirect, url_for
from flask_login import current_user, login_user, logout_user, login_required
from werkzeug.security import generate_password_hash, check_password_hash

from . import db
from .models import Person, Customer, Buyer, Seller, RealEstateAgent


auth = Blueprint('auth', __name__)


@auth.route('/login', methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        return redirect(url_for('views.dashboard'))

    if request.method == 'POST':
        email = request.form.get('email', '').strip().lower()
        password = request.form.get('password', '')
        person = Person.query.filter_by(email=email).first()

        if person and check_password_hash(person.password, password):
            login_user(person, remember=True)
            flash('Logged in successfully!', 'success')
            return redirect(url_for('views.dashboard'))

        flash('Incorrect email or password.', 'error')

    return render_template('login.html', user=current_user)


@auth.route('/sign-up', methods=['GET', 'POST'])
def sign_up():
    if current_user.is_authenticated:
        return redirect(url_for('views.dashboard'))

    if request.method == 'POST':
        account_type = request.form.get('account_type', 'customer')
        email = request.form.get('email', '').strip().lower()
        first_name = request.form.get('firstName', '').strip()
        last_name = request.form.get('lastName', '').strip()
        phone_number = request.form.get('phoneNumber', '').strip()
        password1 = request.form.get('password1', '')
        password2 = request.form.get('password2', '')

        customer_roles = request.form.getlist('customer_roles')
        preferred_property = request.form.get('preferred_property', '').strip()
        preferred_communication = request.form.get('preferred_communication', 'Email').strip()

        license_number = request.form.get('licenseNumber', '').strip()
        agency = request.form.get('agency', '').strip()

        error = None
        if account_type not in ['customer', 'realtor']:
            error = 'Please choose a valid account type.'
        elif Person.query.filter_by(email=email).first():
            error = 'Email already exists.'
        elif len(email) < 4:
            error = 'Please enter a valid email.'
        elif len(first_name) < 2:
            error = 'First name must be at least 2 characters.'
        elif password1 != password2:
            error = "Passwords don't match."
        elif len(password1) < 7:
            error = 'Password must be at least 7 characters.'
        elif account_type == 'customer' and not ({'buyer', 'seller'} & set(customer_roles)):
            error = 'A customer must be a buyer, a seller, or both.'
        elif account_type == 'realtor' and not license_number:
            error = 'A license number is required for a real estate agent.'
        elif account_type == 'realtor' and RealEstateAgent.query.filter_by(license_number=license_number).first():
            error = 'That license number is already registered.'

        if error:
            flash(error, 'error')
        else:
            person = Person(
                email=email,
                first_name=first_name,
                last_name=last_name,
                phone_number=phone_number,
                password=generate_password_hash(password1, method='scrypt'),
            )
            db.session.add(person)
            db.session.flush()

            if account_type == 'customer':
                db.session.add(Customer(person_id=person.person_id))
                if 'buyer' in customer_roles:
                    db.session.add(Buyer(person_id=person.person_id, preferred_property=preferred_property))
                if 'seller' in customer_roles:
                    db.session.add(Seller(person_id=person.person_id, preferred_communication=preferred_communication))
            else:
                db.session.add(RealEstateAgent(
                    license_number=license_number,
                    person_id=person.person_id,
                    agency=agency,
                ))

            db.session.commit()
            login_user(person, remember=True)
            flash('Account created!', 'success')
            return redirect(url_for('views.dashboard'))

    return render_template('sign_up.html', user=current_user)


@auth.route('/logout')
@login_required
def logout():
    logout_user()
    return redirect(url_for('views.home'))
