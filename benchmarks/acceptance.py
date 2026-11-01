"""Controller-owned checks, copied outside the agent workspace for evaluation."""
import unittest
from task_api import TaskAPI


class FilteringAcceptance(unittest.TestCase):
    def setUp(self):
        self.api = TaskAPI()
        for title, status in [('A', 'open'), ('B', 'done'), ('C', 'open')]:
            self.api.dispatch('POST', '/tasks', {'title': title, 'status': status})

    def test_open_and_done(self):
        for status, titles in [('open', ['A', 'C']), ('done', ['B'])]:
            code, tasks = self.api.dispatch('GET', '/tasks?status=' + status)
            self.assertEqual(code, 200)
            self.assertEqual([task['title'] for task in tasks], titles)

    def test_unfiltered_and_unknown_parameter(self):
        for url in ['/tasks', '/tasks?unused=yes']:
            code, tasks = self.api.dispatch('GET', url)
            self.assertEqual(code, 200)
            self.assertEqual([task['title'] for task in tasks], ['A', 'B', 'C'])

    def test_invalid_and_empty_status(self):
        for value in ['invalid', '', 'OPEN']:
            self.assertEqual(self.api.dispatch('GET', '/tasks?status=' + value)[0], 400)

    def test_empty_results_and_no_mutation(self):
        empty = TaskAPI()
        self.assertEqual(empty.dispatch('GET', '/tasks?status=done'), (200, []))
        self.api.dispatch('GET', '/tasks?status=done')
        self.assertEqual(len(self.api.dispatch('GET', '/tasks')[1]), 3)

    def test_repeated_status_uses_first_value(self):
        code, tasks = self.api.dispatch('GET', '/tasks?status=done&status=open')
        self.assertEqual(code, 200)
        self.assertEqual([task['title'] for task in tasks], ['B'])


if __name__ == '__main__':
    unittest.main()
