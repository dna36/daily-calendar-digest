from flask import Blueprint, redirect, url_for, session, flash, request, current_app
from google_auth_oauthlib.flow import Flow
from googleapiclient.discovery import build
import os

bp = Blueprint('auth', __name__)

SCOPES = ['https://www.googleapis.com/auth/calendar.readonly',
          'https://www.googleapis.com/auth/calendar.events.readonly']


@bp.route('/login')
def login():
    secret_path = os.path.join(current_app.root_path, 'client_secret.json')
    flow = Flow.from_client_secrets_file(
        secret_path,
        scopes=SCOPES,
        redirect_uri=url_for('auth.callback', _external=True)
    )
    authorization_url, state = flow.authorization_url(
        access_type='offline',
        include_granted_scopes='true'
    )
    session['oauth_state'] = state
    return redirect(authorization_url)


@bp.route('/callback')
def callback():
    state = session.get('oauth_state')
    secret_path = os.path.join(current_app.root_path, 'client_secret.json')
    flow = Flow.from_client_secrets_file(
        secret_path,
        scopes=SCOPES,
        state=state,
        redirect_uri=url_for('auth.callback', _external=True)
    )

    authorization_response = request.url
    flow.fetch_token(authorization_response=authorization_response)

    credentials = flow.credentials

    # Get user info from Google
    service = build('oauth2', 'v2', credentials=credentials)
    user_info = service.userinfo().get().execute()

    # TODO: Save user to database
    # Save credentials to session for now
    session['credentials'] = {
        'token': credentials.token,
        'refresh_token': credentials.refresh_token,
        'token_uri': credentials.token_uri,
        'client_id': credentials.client_id,
        'client_secret': credentials.client_secret,
        'scopes': credentials.scopes
    }
    session['user_email'] = user_info.get('email')

    flash('登录成功！', 'success')
    return redirect(url_for('main.index'))


@bp.route('/logout')
def logout():
    session.clear()
    flash('已退出登录', 'info')
    return redirect(url_for('main.index'))