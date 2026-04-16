# Changelog

All notable changes to this project will be documented in this file.

## [0.1.0.0] - 2026-04-16

### Added
- Flask web app with Google OAuth login
- Dashboard showing today's calendar events
- Settings page with mail time preference
- Test email endpoint (POST /api/email/test)
- APScheduler daily digest job at 07:00 UTC
- SQLite database with User, Calendar, and MailLog models
- HTML email digest with event times, locations, and meeting links
- Resend API integration for email delivery
- Pytest test suite with 7 tests covering route auth guards
- GitHub Actions CI pipeline

### Changed
- OAuth scopes: calendar.readonly + calendar.events.readonly
