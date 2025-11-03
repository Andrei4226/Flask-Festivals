# app/user_routes.py
import io
import os
from functools import wraps

import pandas as pd
from flask import Blueprint, render_template, flash, redirect, url_for, session, request
from demo_flask_oracle_app.app.models.models import User, Festival, Locatie, Bilet
from demo_flask_oracle_app.app.models.database import db
from demo_flask_oracle_app.app.forms import UserForm, LoginForm

user_routes_blueprint = Blueprint('user_routes', __name__)

def admin_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not session.get('user_id') or not session.get('is_admin'):
            flash("Acces interzis. Doar administratorii pot accesa această pagină.", "danger")
            return redirect(url_for('routes.homepage'))
        return f(*args, **kwargs)
    return decorated_function

@user_routes_blueprint.route('/register', methods=["GET", "POST"])
def register():
    form = UserForm()
    if form.validate_on_submit():
        existing_user = User.query.filter_by(username=form.username.data).first()
        if existing_user:
            flash('Utilizatorul există deja.', 'danger')
            return redirect(url_for('user_routes.register'))

        user = User(
            username=form.username.data,
            email=form.email.data,
            password=form.password.data
        )
        db.session.add(user)
        db.session.commit()
        flash('Contul a fost creat cu succes!', 'success')
        return redirect(url_for('routes.homepage'))
    return render_template('register.html', form=form)

@user_routes_blueprint.route('/users')
@admin_required
def list_users():
    users = User.query.all()
    return render_template('list_users.html', users=users)

@user_routes_blueprint.route('/edit-user/<int:user_id>', methods=["GET", "POST"])
def edit_user(user_id):
    user = User.query.get_or_404(user_id)
    form = UserForm(obj=user)
    if form.validate_on_submit():
        user.username = form.username.data
        user.email = form.email.data
        user.password = form.password.data
        db.session.commit()
        flash('Datele utilizatorului au fost actualizate cu succes!', 'success')
        return redirect(url_for('user_routes.list_users'))
    return render_template('edit_user.html', form=form, user_id=user.id)

@user_routes_blueprint.route('/login', methods=['GET', 'POST'])
def login():
    form = LoginForm()
    if form.validate_on_submit():
        user = User.query.filter_by(username=form.username.data).first()
        if user and user.password == form.password.data:  # în practică, folosește hash!
            session['user_id'] = user.id
            session['username'] = user.username
            session['is_admin'] = user.is_admin
            flash('Autentificare reușită!', 'success')
            return redirect(url_for('routes.homepage'))
        else:
            flash('Nume de utilizator sau parolă greșită.', 'danger')
    return render_template('login.html', form=form)

@user_routes_blueprint.route('/logout')
def logout():
    session.clear()
    flash('Ai fost delogat.', 'info')
    return redirect(url_for('routes.homepage'))

@user_routes_blueprint.route('/cart')
def view_cart():
    cart = session.get('cart', [])

    items = []
    for item in cart:
        festival = Festival.query.get(item['festival_id'])
        locatie = Locatie.query.get(item['locatie_id'])
        items.append({
            'festival': festival,
            'locatie': locatie,
            'quantity': item['quantity']
        })

    return render_template('cart.html', items=items)

@user_routes_blueprint.route('/checkout', methods=['GET', 'POST'])
def checkout():
    cart = session.get('cart', [])
    if not cart:
        flash('Coșul tău este gol.', 'warning')
        return redirect(url_for('routes.homepage'))

    if 'user_id' not in session:
        flash('Trebuie să fii autentificat pentru a finaliza comanda.', 'danger')
        return redirect(url_for('user_routes.login'))

    if request.method == 'POST' and 'submitted' in request.form:
        form_data = []
        for i in range(len(session.get('form_data', []))):
            nume = request.form.get(f'nume_{i}')
            prenume = request.form.get(f'prenume_{i}')
            form_data.append({
                'nume': nume,
                'prenume': prenume,
                'festival_id': session['form_data'][i]['festival_id'],
                'locatie_id': session['form_data'][i]['locatie_id']
            })
        session['form_data'] = form_data
        session['submitted_checkout'] = True
        return redirect(url_for('user_routes.checkout'))

    if 'form_data' not in session:
        session['form_data'] = [
            {'nume': '', 'prenume': '', 'festival_id': item['festival_id'], 'locatie_id': item['locatie_id']}
            for item in cart for _ in range(item['quantity'])
        ]

    if session.get('submitted_checkout'):
        for bilet_data in session['form_data']:
            bilet = Bilet(
                nume_client=bilet_data['nume'],
                prenume_client=bilet_data['prenume'],
                festival_id=bilet_data['festival_id'],
                locatie_id=bilet_data['locatie_id'],
                user_id=session['user_id']
            )
            db.session.add(bilet)
        db.session.commit()
        session.pop('cart', None)
        session.pop('form_data', None)
        session['submitted_checkout'] = False
        flash('Biletele au fost cumpărate cu succes!', 'success')
        return redirect(url_for('routes.homepage'))

    return render_template('checkout.html', form_data=session['form_data'], Festival=Festival, Locatie=Locatie)