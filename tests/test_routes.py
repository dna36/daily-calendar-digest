import pytest
from unittest.mock import patch, MagicMock


class TestMainRoutes:
    def test_index_renders(self, client):
        """Landing page loads without login."""
        response = client.get('/')
        assert response.status_code == 200
        assert b'/login' in response.data  # has Google login button

    def test_dashboard_redirects_unauthenticated(self, client):
        """Dashboard redirects to login when not authenticated."""
        response = client.get('/dashboard')
        assert response.status_code == 302

    def test_settings_redirects_unauthenticated(self, client):
        """Settings page redirects to login when not authenticated."""
        response = client.get('/settings')
        assert response.status_code == 302

    def test_logout_redirects(self, client):
        """Logout clears session and redirects."""
        response = client.get('/logout', follow_redirects=True)
        assert response.status_code == 200


class TestCalendarAPI:
    def test_events_requires_auth(self, client):
        """Calendar events endpoint requires login."""
        response = client.get('/api/calendar/events')
        assert response.status_code == 401

    def test_calendars_requires_auth(self, client):
        """Calendar list endpoint requires login."""
        response = client.get('/api/calendar/calendars')
        assert response.status_code == 401


class TestEmailAPI:
    def test_test_email_requires_auth(self, client):
        """Test email endpoint requires login."""
        response = client.post('/api/email/test')
        assert response.status_code == 401
