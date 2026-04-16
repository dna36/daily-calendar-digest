"""
APScheduler job: sends daily digest emails to all active subscribers.
Run with: python scheduler.py
Or import start_scheduler() from app.py on startup.
"""
import os
import resend
from datetime import datetime, date
from google.oauth2.credentials import Credentials
from google.auth.transport.requests import Request as GoogleRequest
from googleapiclient.discovery import build

from app import create_app, db
from models import User, MailLog

app = create_app()


def fetch_today_events(credentials):
    service = build('calendar', 'v3', credentials=credentials)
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
            events.append({
                'summary': event.get('summary', '无标题'),
                'start': start.get('dateTime', start.get('date', '')),
                'end': event.get('end', {}).get('dateTime', ''),
                'location': event.get('location', ''),
                'meetingLink': event.get('conferenceData', {}).get('entryPoints', [{}])[0].get('uri', ''),
            })
        page_token = response.get('nextPageToken')
        if not page_token:
            break
    return events


def render_email_html(events):
    date_str = date.today().strftime('%Y年%m月%d日')
    total_minutes = 0
    for e in events:
        if e['start'] and e['end']:
            try:
                start_dt = datetime.fromisoformat(e['start'].replace('Z', '+00:00'))
                end_dt = datetime.fromisoformat(e['end'].replace('Z', '+00:00'))
                total_minutes += (end_dt - start_dt).seconds // 60
            except Exception:
                pass
    hours = total_minutes // 60
    mins = total_minutes % 60
    duration_str = f'{hours} 小时 {mins} 分钟' if hours else f'{mins} 分钟'

    event_rows = ''
    for e in events:
        start_display = ''
        end_display = ''
        if e['start']:
            try:
                start_dt = datetime.fromisoformat(e['start'].replace('Z', '+00:00'))
                start_display = start_dt.strftime('%H:%M')
            except Exception:
                start_display = '全天'
        if e['end']:
            try:
                end_dt = datetime.fromisoformat(e['end'].replace('Z', '+00:00'))
                end_display = end_dt.strftime('%H:%M')
            except Exception:
                end_display = ''
        meeting_html = f'<a href="{e["meetingLink"]}" style="color:#4285f4;">加入会议</a>' if e['meetingLink'] else ''
        location_html = f'<span>📍 {e["location"]}</span>' if e['location'] else ''
        event_rows += f'''
        <tr>
            <td style="padding:10px 16px;border-bottom:1px solid #eee;vertical-align:top;">
                <div style="color:#4285f4;font-weight:600;">{start_display} - {end_display}</div>
            </td>
            <td style="padding:10px 16px;border-bottom:1px solid #eee;">
                <div style="font-weight:500;color:#333;">{e["summary"]}</div>
                <div style="font-size:12px;color:#888;margin-top:4px;">{location_html} {meeting_html}</div>
            </td>
        </tr>'''

    summary_line = f'今日 {len(events)} 个会议 · 共 {duration_str}' if events else ''
    empty_msg = '<div style="padding:24px;text-align:center;color:#999;font-size:14px;">今天没有安排 🎉</div>' if not events else ''

    return f'''<!DOCTYPE html><html><body style="margin:0;padding:0;background:#f5f5f5;font-family:-apple-system,BlinkMacSystemFont,'Segoe UI',Roboto,sans-serif;">
<div style="max-width:600px;margin:0 auto;padding:20px;">
<div style="background:white;border-radius:12px;overflow:hidden;box-shadow:0 2px 10px rgba(0,0,0,0.1);">
<div style="background:#4285f4;padding:24px;color:white;">
<div style="font-size:14px;opacity:0.9;">📧 每日日程简报</div>
<div style="font-size:22px;font-weight:700;margin-top:4px;">{date_str}</div>
<div style="font-size:13px;opacity:0.8;margin-top:8px;">{summary_line}</div>
</div>
<table style="width:100%;border-collapse:collapse;">{event_rows}</table>
{empty_msg}
</div>
<div style="text-align:center;padding:16px;font-size:12px;color:#aaa;">
由 <a href="#" style="color:#aaa;">日程助手</a> 自动发送
</div>
</div>
</body></html>'''


def send_daily_digest():
    """APScheduler job: send digest to all active users."""
    with app.app_context():
        users = User.query.filter_by(is_active=True).all()
        api_key = os.environ.get('RESEND_API_KEY', '')
        from_email = os.environ.get('MAIL_FROM_EMAIL', 'noreply@example.com')

        if not api_key:
            print('[scheduler] RESEND_API_KEY not set, skipping.')
            return

        for user in users:
            if not user.refresh_token:
                continue

            try:
                creds = Credentials(
                    token=None,
                    refresh_token=user.refresh_token,
                    token_uri='https://oauth2.googleapis.com/token',
                    client_id=os.environ.get('GOOGLE_CLIENT_ID'),
                    client_secret=os.environ.get('GOOGLE_CLIENT_SECRET'),
                )
                # Force refresh
                creds.refresh(GoogleRequest())

                events = fetch_today_events(creds)
                html = render_email_html(events)

                r = resend.Resend(api_key)
                r.emails.send({
                    'from': f'日程助手 <{from_email}>',
                    'to': user.email,
                    'subject': f'📋 {date.today().strftime("%m月%d日")} 日程简报 - {len(events)}个会议',
                    'html': html,
                })

                log = MailLog(
                    user_id=user.id,
                    event_count=len(events),
                    status='success',
                )
                user.last_mail_sent = datetime.utcnow()
                db.session.add(log)
                db.session.commit()
                print(f'[scheduler] Sent digest to {user.email} ({len(events)} events)')
            except Exception as ex:
                log = MailLog(
                    user_id=user.id,
                    event_count=0,
                    status='failed',
                    error_message=str(ex),
                )
                db.session.add(log)
                db.session.commit()
                print(f'[scheduler] Failed for {user.email}: {ex}')


def start_scheduler():
    from apscheduler.schedulers.background import BackgroundScheduler
    scheduler = BackgroundScheduler()
    scheduler.add_job(send_daily_digest, 'cron', hour=7, minute=0, misfire_grace_time=3600)
    scheduler.start()
    print('[scheduler] Started. Daily digest scheduled for 07:00.')
    return scheduler
