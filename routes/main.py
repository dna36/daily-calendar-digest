from flask import Blueprint, render_template, redirect, url_for, session, flash, request

bp = Blueprint('main', __name__)


@bp.route('/')
def index():
    if 'credentials' in session:
        return render_template('dashboard.html', email=session.get('user_email'))
    return render_template('index.html')


@bp.route('/dashboard')
def dashboard():
    if 'credentials' not in session:
        flash('请先登录', 'warning')
        return redirect(url_for('main.index'))
    return render_template('dashboard.html', email=session.get('user_email'))


@bp.route('/settings', methods=['GET', 'POST'])
def settings():
    if 'credentials' not in session:
        flash('请先登录', 'warning')
        return redirect(url_for('main.index'))

    if request.method == 'POST':
        mail_time = request.form.get('mail_time', '07:00')
        session['mail_time'] = mail_time
        flash('设置已保存', 'success')
        return redirect(url_for('main.settings'))

    current_time = session.get('mail_time', '07:00')
    return render_template('settings.html', email=session.get('user_email'), current_time=current_time)