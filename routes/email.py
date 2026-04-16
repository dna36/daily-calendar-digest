from flask import Blueprint, jsonify, request, session
from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build
from datetime import datetime, date, timedelta
from app import db
from models import User, MailLog
import resend

email_bp = Blueprint('email', __name__, url_prefix='/api/email')


def get_credentials():
    if 'credentials' not in session:
        return None
    return Credentials(**session['credentials'])


def get_user():
    email = session.get('user_email')
    if not email:
        return None
    # TODO: load from DB
    return email


def fetch_today_events(credentials):
    """Fetch today's calendar events."""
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
    """Render the email HTML for daily digest."""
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

    return f'''
    <!DOCTYPE html>
    <html>
    <body style="margin:0;padding:0;background:#f5f5f5;font-family:-apple-system,BlinkMacSystemFont,'Segoe UI',Roboto,sans-serif;">
        <div style="max-width:600px;margin:0 auto;padding:20px;">
            <div style="background:white;border-radius:12px;overflow:hidden;box-shadow:0 2px 10px rgba(0,0,0,0.1);">
                <div style="background:#4285f4;padding:24px;color:white;">
                    <div style="font-size:14px;opacity:0.9;">📧 每日日程简报</div>
                    <div style="font-size:22px;font-weight:700;margin-top:4px;">{date_str}</div>
                    <div style="font-size:13px;opacity:0.8;margin-top:8px;">
                        今日 {len(events)} 个会议
                        {"".join([f" · 共 {hours} 小时 {mins} 分钟" if hours else f" · 共 {mins} 分钟" for _ in events]) if events else ""}
                    </div>
                </div>
                <table style="width:100%;border-collapse:collapse;">
                    {event_rows}
                </table>
                {('<div style="padding:24px;text-align:center;color:#999;font-size:14px;">今天没有安排 🎉</div>') if not events else ''}
            </div>
            <div style="text-align:center;padding:16px;font-size:12px;color:#aaa;">
                由 <a href="#" style="color:#aaa;">日程助手</a> 自动发送 · <a href="{request.host_url}settings" style="color:#aaa;">管理订阅</a>
            </div>
        </div>
    </body>
    </html>'''


@email_bp.route('/test', methods=['POST'])
def send_test_email():
    user_email = session.get('user_email')
    if not user_email:
        return jsonify({'success': False, 'error': '未登录'}), 401

    credentials = get_credentials()
    if not credentials:
        return jsonify({'success': False, 'error': '凭证失效，请重新登录'}), 401

    try:
        events = fetch_today_events(credentials)
    except Exception as ex:
        return jsonify({'success': False, 'error': f'获取日历失败: {str(ex)}'}), 500

    api_key = __import__('os').environ.get('RESEND_API_KEY', '')
    if not api_key:
        return jsonify({'success': False, 'error': 'Resend API 未配置'}), 500

    try:
        html = render_email_html(events)
        rend = resend.Resend(api_key)
        rend.emails.send({
            'from': '日程助手 <noreply@example.com>',
            'to': user_email,
            'subject': f'📋 测试邮件 - 今日{len(events)}个会议预览',
            'html': html,
        })
        return jsonify({'success': True, 'message': '测试邮件已发送'})
    except Exception as ex:
        return jsonify({'success': False, 'error': str(ex)}), 500
