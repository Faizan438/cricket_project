import os
import secrets
import sqlite3

from flask import Flask, abort, flash, redirect, render_template, request, session, url_for
from sqlalchemy import event
from sqlalchemy.engine import Engine

from crud import GROUPS, bp
from models import AppUser, db


@event.listens_for(Engine, 'connect')
def enforce_foreign_keys(conn, _):
    if isinstance(conn, sqlite3.Connection):
        conn.execute('PRAGMA foreign_keys=ON')


def create_app():
    app = Flask(__name__, template_folder='Templates', static_folder='Static', static_url_path='/static')
    database_url = os.environ.get('DATABASE_URL', 'sqlite:///cricket.db')
    if database_url.startswith('postgres://'):
        database_url = 'postgresql+psycopg://' + database_url[len('postgres://'):]
    elif database_url.startswith('postgresql://'):
        database_url = 'postgresql+psycopg://' + database_url[len('postgresql://'):]
    secret_key = os.environ.get('SECRET_KEY')
    if not secret_key and os.environ.get('PORT'):
        raise RuntimeError('Set SECRET_KEY in the deployment environment.')
    app.config.update(SECRET_KEY=secret_key or 'dev-only-change-me',
                      SQLALCHEMY_DATABASE_URI=database_url,
                      SESSION_COOKIE_HTTPONLY=True,
                      SESSION_COOKIE_SECURE=bool(os.environ.get('PORT')),
                      SESSION_COOKIE_SAMESITE='Lax')
    db.init_app(app)
    app.register_blueprint(bp)
    with app.app_context():
        db.create_all()
        admin_username = os.environ.get('INITIAL_ADMIN_USERNAME', '').strip()
        admin_password = os.environ.get('INITIAL_ADMIN_PASSWORD', '')
        if bool(admin_username) != bool(admin_password):
            raise RuntimeError('Set both INITIAL_ADMIN_USERNAME and INITIAL_ADMIN_PASSWORD to bootstrap an admin.')
        if admin_username and admin_password:
            if len(admin_username) > 40 or len(admin_password) < 12:
                raise RuntimeError('Use an admin username up to 40 characters and a password of at least 12 characters.')
            if not AppUser.query.filter_by(username=admin_username).first():
                admin = AppUser(username=admin_username, role='admin')
                admin.set_password(admin_password)
                db.session.add(admin)
                db.session.commit()

    @app.before_request
    def check_csrf():
        if request.method == 'POST' and request.form.get('_csrf') != session.get('_csrf'):
            abort(400)

    @app.before_request
    def require_login():
        if request.endpoint not in ('login', 'static') and 'user' not in session:
            next_url = request.full_path.rstrip('?')
            return redirect(url_for('login', next=next_url))

    @app.context_processor
    def inject():
        session.setdefault('_csrf', secrets.token_hex(16))
        return dict(GROUPS=GROUPS, csrf=session['_csrf'])

    @app.route('/login', methods=['GET', 'POST'])
    def login():
        if request.method == 'POST':
            user = AppUser.query.filter_by(username=request.form.get('username', '').strip()).first()
            if user and user.check(request.form.get('password', '')):
                session['user'] = user.username
                flash(f'Welcome back, {user.username}.', 'success')
                nxt = request.args.get('next', '')
                return redirect(nxt if nxt.startswith('/') and not nxt.startswith('//') else url_for('crud.home'))
            flash('Wrong username or password.', 'error')
        return render_template('login.html')

    @app.post('/logout')
    def logout():
        session.pop('user', None)
        flash('You are logged out.', 'success')
        return redirect(url_for('crud.home'))

    return app


if __name__ == '__main__':
    create_app().run(debug=True)
