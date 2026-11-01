import unittest
from task_api import TaskAPI


class TaskTests(unittest.TestCase):
    def test_create_and_list(self):
        api = TaskAPI()
        code, task = api.dispatch('POST', '/tasks', {'title': 'First task'})
        self.assertEqual(code, 201)
        self.assertEqual(task, {'id': 1, 'title': 'First task', 'status': 'open'})
        self.assertEqual(api.dispatch('GET', '/tasks'), (200, [task]))

    def test_invalid_title_and_route(self):
        api = TaskAPI()
        self.assertEqual(api.dispatch('POST', '/tasks', {'title': ''})[0], 400)
        self.assertEqual(api.dispatch('GET', '/missing')[0], 404)
