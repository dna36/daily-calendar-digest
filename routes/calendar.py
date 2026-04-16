from flask import Blueprint, jsonify, session
from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build
from datetime import datetime, date
from app import db
from models import User, Calendar

bp = Blueprint('calendar', __name__, url_prefix='/api/calendar')


def get_credentials():
    """从 session 获取 Google 凭证"""
    if 'credentials' not in session:
        return None
    return Credentials(**session['credentials'])


@bp.route('/events')
def get_events():
    """获取今日事件"""
    credentials = get_credentials()
    if not credentials:
        return jsonify({'error': '未登录'}), 401

    service = build('calendar', 'v3', credentials=credentials)

    # 获取今日日期范围
    today = date.today()
    time_min = datetime(today.year, today.month, today.day).isoformat() + 'Z'
    time_max = datetime(today.year, today.month, today.day, 23, 59, 59).isoformat() + 'Z'

    events = []
    page_token = None

    while True:
        response = service.events().list(
            calendarId='primary',
            timeMin=time_min,
            timeMax=time_max,
            singleEvents=True,
            orderBy='startTime',
            pageToken=page_token
        ).execute()

        for event in response.get('items', []):
            start = event.get('start', {})
            end = event.get('end', {})

            events.append({
                'id': event['id'],
                'summary': event.get('summary', '无标题'),
                'start': start.get('dateTime', start.get('date')),
                'end': end.get('dateTime', end.get('date')),
                'location': event.get('location', ''),
                'description': event.get('description', ''),
                'attendees': [a.get('email') for a in event.get('attendees', [])],
                'hangoutLink': event.get('hangoutLink', ''),
                'meetingLink': event.get('conferenceData', {}).get('entryPoints', [{}])[0].get('uri', '')
            })

        page_token = response.get('nextPageToken')
        if not page_token:
            break

    return jsonify({
        'date': today.isoformat(),
        'count': len(events),
        'events': events
    })


@bp.route('/calendars')
def get_calendars():
    """获取用户日历列表"""
    credentials = get_credentials()
    if not credentials:
        return jsonify({'error': '未登录'}), 401

    service = build('calendar', 'v3', credentials=credentials)

    calendars = []
    page_token = None

    while True:
        response = service.calendarList().list(
            pageToken=page_token
        ).execute()

        for cal in response.get('items', []):
            calendars.append({
                'id': cal['id'],
                'summary': cal.get('summary', '未命名'),
                'primary': cal.get('primary', False)
            })

        page_token = response.get('nextPageToken')
        if not page_token:
            break

    return jsonify({'calendars': calendars})