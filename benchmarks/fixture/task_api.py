"""Tiny in-memory task API. No framework or external services."""
from urllib.parse import urlsplit


class TaskAPI:
    def __init__(self):
        self.tasks = []

    def dispatch(self, method, url, body=None):
        path = urlsplit(url).path
        if method == 'GET' and path == '/tasks':
            return 200, list(self.tasks)
        if method == 'POST' and path == '/tasks':
            if not isinstance(body, dict) or not isinstance(body.get('title'), str) or not body['title'].strip():
                return 400, {'error': 'title is required'}
            task = {'id': len(self.tasks) + 1, 'title': body['title'],
                    'status': body.get('status', 'open')}
            if task['status'] not in ('open', 'done'):
                return 400, {'error': 'invalid status'}
            self.tasks.append(task)
            return 201, dict(task)
        return 404, {'error': 'not found'}
