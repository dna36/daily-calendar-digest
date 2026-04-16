# Entry point for running the Flask development server.
# Usage: python run.py

from app import create_app

app = create_app()

if __name__ == '__main__':
    # Start scheduler only in main process (not reloader sub-process)
    import atexit
    from scheduler import start_scheduler

    sched = start_scheduler()
    atexit.register(lambda: sched.shutdown(wait=False))

    app.run(debug=True, host='0.0.0.0', port=5000)
