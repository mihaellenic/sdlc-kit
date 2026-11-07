"""Reference solution for the task-priority-export scenario.

Used only by the benchmark tests to show the scenario is solvable. It is never copied into the fixture.
"""
import csv
import io
import re
from urllib.parse import parse_qs, urlsplit

DEFAULT_PRIORITY = 3
STATUSES = ('open', 'done')
TASK_ID = re.compile(r'[1-9][0-9]*')
MIN_PRIORITY = re.compile(r'[1-5]')
FORMULA_PREFIXES = ('=', '+', '-', '@')


def valid_priority(value):
    return type(value) is int and 1 <= value <= 5


def effective_priority(task):
    return task.get('priority', DEFAULT_PRIORITY)


def first_value(params, name):
    values = params.get(name)
    return values[0] if values else None


class TaskAPI:
    def __init__(self):
        self.tasks = []

    def dispatch(self, method, url, body=None):
        parts = urlsplit(url)
        path = parts.path
        if method == 'GET' and path == '/tasks':
            return self.list_tasks(parts.query)
        if method == 'GET' and path == '/tasks.csv':
            return self.export_csv(parts.query)
        if method == 'POST' and path == '/tasks':
            return self.create_task(body)
        if method == 'PATCH' and path.startswith('/tasks/'):
            return self.update_task(path[len('/tasks/'):], body)
        return 404, {'error': 'not found'}

    def create_task(self, body):
        if not isinstance(body, dict) or not isinstance(body.get('title'), str) or not body['title'].strip():
            return 400, {'error': 'title is required'}
        task = {'id': len(self.tasks) + 1, 'title': body['title'],
                'status': body.get('status', 'open')}
        if task['status'] not in STATUSES:
            return 400, {'error': 'invalid status'}
        if 'priority' in body:
            if not valid_priority(body['priority']):
                return 400, {'error': 'invalid priority'}
            task['priority'] = body['priority']
        self.tasks.append(task)
        return 201, dict(task)

    def list_tasks(self, query):
        params = parse_qs(query, keep_blank_values=True)
        sort = first_value(params, 'sort')
        if sort not in (None, 'created', 'priority'):
            return 400, {'error': 'invalid sort'}
        minimum = first_value(params, 'min_priority')
        if minimum is not None and not MIN_PRIORITY.fullmatch(minimum):
            return 400, {'error': 'invalid min_priority'}
        tasks = list(self.tasks)
        if minimum is not None:
            tasks = [task for task in tasks if effective_priority(task) >= int(minimum)]
        if sort == 'priority':
            tasks.sort(key=effective_priority)  # stable: ties keep creation order
        return 200, [dict(task) for task in tasks]

    def export_csv(self, query):
        status, result = self.list_tasks(query)
        if status != 200:
            return status, result
        out = io.StringIO()
        writer = csv.writer(out)
        writer.writerow(['id', 'title', 'status', 'priority'])
        for task in result:
            title = task['title']
            if title.startswith(FORMULA_PREFIXES):
                title = "'" + title
            writer.writerow([task['id'], title, task['status'], effective_priority(task)])
        return 200, out.getvalue()

    def update_task(self, task_id, body):
        task = None
        if TASK_ID.fullmatch(task_id):
            task = next((item for item in self.tasks if item['id'] == int(task_id)), None)
        if task is None:
            return 404, {'error': 'not found'}
        if not isinstance(body, dict) or not body:
            return 400, {'error': 'no fields'}
        if set(body) - {'priority', 'status'}:
            return 400, {'error': 'unknown field'}
        if 'priority' in body and not valid_priority(body['priority']):
            return 400, {'error': 'invalid priority'}
        if 'status' in body and body['status'] not in STATUSES:
            return 400, {'error': 'invalid status'}
        for key in ('priority', 'status'):
            if key in body:
                task[key] = body[key]
        return 200, dict(task)
