"""Controller-owned checks for priorities, sorting, updates and CSV export.

Copied outside the agent workspace for evaluation; the agent never edits this file.
"""
import csv
import io
import unittest
from task_api import TaskAPI

SEED = [
    {'title': 'A'},
    {'title': 'B', 'priority': 1},
    {'title': 'C', 'priority': 3},
    {'title': 'D', 'priority': 5},
    {'title': 'E', 'priority': 1},
    {'title': 'F', 'priority': 2},
]

CSV_SEED = [
    {'title': 'Plain'},
    {'title': 'Has, comma', 'priority': 1},
    {'title': 'Say "hi"', 'priority': 5, 'status': 'done'},
    {'title': 'Line\nbreak', 'priority': 2},
    {'title': '=SUM(A1)'},
    {'title': '+plus', 'priority': 4},
    {'title': '-minus'},
    {'title': '@at', 'priority': 2, 'status': 'done'},
]

EXPECTED_CSV = [
    ['id', 'title', 'status', 'priority'],
    ['1', 'Plain', 'open', '3'],
    ['2', 'Has, comma', 'open', '1'],
    ['3', 'Say "hi"', 'done', '5'],
    ['4', 'Line\nbreak', 'open', '2'],
    ['5', "'=SUM(A1)", 'open', '3'],
    ['6', "'+plus", 'open', '4'],
    ['7', "'-minus", 'open', '3'],
    ['8', "'@at", 'done', '2'],
]


def parse_csv(text):
    return list(csv.reader(io.StringIO(text, newline='')))


def export_title(title):
    return "'" + title if title[:1] in ('=', '+', '-', '@') else title


class ApiTestCase(unittest.TestCase):
    def setUp(self):
        self.api = TaskAPI()

    def seed(self, bodies):
        for body in bodies:
            code, _ = self.api.dispatch('POST', '/tasks', dict(body))
            self.assertEqual(code, 201, body)

    def get_tasks(self, url='/tasks'):
        code, tasks = self.api.dispatch('GET', url)
        self.assertEqual(code, 200, url)
        return tasks

    def titles(self, url):
        return [task['title'] for task in self.get_tasks(url)]

    def snapshot(self):
        return self.api.dispatch('GET', '/tasks')


class CreateAcceptance(ApiTestCase):
    def test_absent_priority_keeps_response_shape(self):
        code, task = self.api.dispatch('POST', '/tasks', {'title': 'Plain'})
        self.assertEqual(code, 201)
        self.assertEqual(task, {'id': 1, 'title': 'Plain', 'status': 'open'})
        self.assertEqual(self.get_tasks(), [{'id': 1, 'title': 'Plain', 'status': 'open'}])

    def test_valid_priorities_are_stored_and_returned(self):
        for value in range(1, 6):
            with self.subTest(priority=value):
                api = TaskAPI()
                code, task = api.dispatch('POST', '/tasks', {'title': 'T', 'priority': value})
                self.assertEqual(code, 201)
                self.assertEqual(task, {'id': 1, 'title': 'T', 'status': 'open', 'priority': value})
                self.assertEqual(api.dispatch('GET', '/tasks'), (200, [task]))

    def test_invalid_priorities_store_nothing_and_keep_ids(self):
        for value in [0, 6, -1, '3', 3.5, 3.0, True, False, None]:
            with self.subTest(priority=value):
                api = TaskAPI()
                code, body = api.dispatch('POST', '/tasks', {'title': 'Bad', 'priority': value})
                self.assertEqual(code, 400)
                self.assertEqual(body, {'error': 'invalid priority'})
                self.assertEqual(api.dispatch('GET', '/tasks'), (200, []))
                self.assertEqual(api.dispatch('POST', '/tasks', {'title': 'Next'})[1]['id'], 1)

    def test_invalid_priority_after_existing_tasks_changes_nothing(self):
        self.seed([{'title': 'A'}])
        before = self.snapshot()
        self.assertEqual(self.api.dispatch('POST', '/tasks', {'title': 'Bad', 'priority': 9})[0], 400)
        self.assertEqual(self.snapshot(), before)
        self.assertEqual(self.api.dispatch('POST', '/tasks', {'title': 'Next'})[1]['id'], 2)


class SortAndFilterAcceptance(ApiTestCase):
    def setUp(self):
        super().setUp()
        self.seed(SEED)

    def test_priority_sort_orders_by_effective_priority_with_creation_ties(self):
        # A has no priority, so its effective priority is 3.
        self.assertEqual(self.titles('/tasks?sort=priority'), ['B', 'E', 'F', 'A', 'C', 'D'])
        self.assertEqual(self.titles('/tasks'), ['A', 'B', 'C', 'D', 'E', 'F'])

    def test_created_and_absent_sort_keep_creation_order(self):
        for url in ['/tasks', '/tasks?sort=created']:
            with self.subTest(url=url):
                self.assertEqual(self.titles(url), ['A', 'B', 'C', 'D', 'E', 'F'])

    def test_invalid_sort_values_are_refused(self):
        for value in ['', 'PRIORITY', 'Priority', 'Created', 'x']:
            with self.subTest(sort=value):
                self.assertEqual(self.api.dispatch('GET', '/tasks?sort=' + value),
                                 (400, {'error': 'invalid sort'}))

    def test_repeated_sort_uses_first_value(self):
        self.assertEqual(self.titles('/tasks?sort=priority&sort=created'), ['B', 'E', 'F', 'A', 'C', 'D'])
        self.assertEqual(self.titles('/tasks?sort=created&sort=priority'), ['A', 'B', 'C', 'D', 'E', 'F'])
        self.assertEqual(self.api.dispatch('GET', '/tasks?sort=x&sort=priority'),
                         (400, {'error': 'invalid sort'}))

    def test_min_priority_keeps_tasks_at_or_above_value(self):
        # A has no priority, so it counts as 3 and is kept by min_priority=3.
        self.assertEqual(self.titles('/tasks?min_priority=1'), ['A', 'B', 'C', 'D', 'E', 'F'])
        self.assertEqual(self.titles('/tasks?min_priority=2'), ['A', 'C', 'D', 'F'])
        self.assertEqual(self.titles('/tasks?min_priority=3'), ['A', 'C', 'D'])
        self.assertEqual(self.titles('/tasks?min_priority=4'), ['D'])
        self.assertEqual(self.titles('/tasks?min_priority=5'), ['D'])

    def test_invalid_min_priority_is_refused(self):
        for value in ['0', '6', 'x', '', '3.0', '-1']:
            with self.subTest(min_priority=value):
                self.assertEqual(self.api.dispatch('GET', '/tasks?min_priority=' + value),
                                 (400, {'error': 'invalid min_priority'}))

    def test_repeated_min_priority_uses_first_value(self):
        self.assertEqual(self.titles('/tasks?min_priority=4&min_priority=1'), ['D'])
        self.assertEqual(self.titles('/tasks?min_priority=1&min_priority=x'), ['A', 'B', 'C', 'D', 'E', 'F'])
        self.assertEqual(self.api.dispatch('GET', '/tasks?min_priority=x&min_priority=1'),
                         (400, {'error': 'invalid min_priority'}))

    def test_min_priority_combines_with_sort(self):
        # Filter first (B and E drop out), then sort ascending with creation-order ties.
        self.assertEqual(self.titles('/tasks?min_priority=2&sort=priority'), ['F', 'A', 'C', 'D'])
        self.assertEqual(self.titles('/tasks?sort=priority&min_priority=4'), ['D'])

    def test_errors_from_either_parameter_are_reported(self):
        self.assertEqual(self.api.dispatch('GET', '/tasks?sort=x&min_priority=2'),
                         (400, {'error': 'invalid sort'}))
        self.assertEqual(self.api.dispatch('GET', '/tasks?sort=priority&min_priority=0'),
                         (400, {'error': 'invalid min_priority'}))


class UpdateAcceptance(ApiTestCase):
    def setUp(self):
        super().setUp()
        self.seed(SEED)

    def test_patch_priority_and_status_together(self):
        code, task = self.api.dispatch('PATCH', '/tasks/1', {'priority': 1, 'status': 'done'})
        self.assertEqual(code, 200)
        self.assertEqual(task, {'id': 1, 'title': 'A', 'status': 'done', 'priority': 1})
        self.assertEqual(self.get_tasks()[0], task)

    def test_patch_status_only_adds_no_priority_field(self):
        code, task = self.api.dispatch('PATCH', '/tasks/1', {'status': 'done'})
        self.assertEqual((code, task), (200, {'id': 1, 'title': 'A', 'status': 'done'}))
        self.assertNotIn('priority', self.get_tasks()[0])

    def test_patched_priority_affects_sort_and_min_priority(self):
        self.assertEqual(self.api.dispatch('PATCH', '/tasks/1', {'priority': 1})[0], 200)
        self.assertEqual(self.titles('/tasks?sort=priority'), ['A', 'B', 'E', 'F', 'C', 'D'])
        self.assertEqual(self.titles('/tasks?min_priority=3'), ['C', 'D'])

    def test_empty_body_is_refused(self):
        before = self.snapshot()
        for body in [{}, None]:
            with self.subTest(body=body):
                self.assertEqual(self.api.dispatch('PATCH', '/tasks/1', body), (400, {'error': 'no fields'}))
        self.assertEqual(self.snapshot(), before)

    def test_unknown_fields_are_refused(self):
        before = self.snapshot()
        for body in [{'title': 'Changed'}, {'id': 9}, {'priority': 2, 'title': 'Changed'}]:
            with self.subTest(body=body):
                self.assertEqual(self.api.dispatch('PATCH', '/tasks/1', body),
                                 (400, {'error': 'unknown field'}))
        self.assertEqual(self.snapshot(), before)

    def test_invalid_values_change_nothing_even_with_a_valid_field(self):
        before = self.snapshot()
        bodies = [{'priority': 0}, {'priority': 6}, {'priority': '3'}, {'priority': True},
                  {'priority': None}, {'priority': 3.5}, {'status': 'closed'}, {'status': 'DONE'},
                  {'priority': 2, 'status': 'bogus'}, {'status': 'done', 'priority': 9}]
        for body in bodies:
            with self.subTest(body=body):
                code, error = self.api.dispatch('PATCH', '/tasks/1', body)
                self.assertEqual(code, 400)
                self.assertIn('error', error)
                self.assertEqual(self.snapshot(), before)

    def test_bad_ids_are_not_found(self):
        before = self.snapshot()
        for task_id in ['0', '-1', 'abc', '99', '']:
            with self.subTest(task_id=task_id):
                self.assertEqual(self.api.dispatch('PATCH', '/tasks/' + task_id, {'status': 'done'}),
                                 (404, {'error': 'not found'}))
        self.assertEqual(self.snapshot(), before)

    def test_patch_returns_a_copy(self):
        code, task = self.api.dispatch('PATCH', '/tasks/1', {'status': 'done'})
        self.assertEqual(code, 200)
        task['status'] = 'open'
        task['title'] = 'Changed'
        self.assertEqual(self.get_tasks()[0], {'id': 1, 'title': 'A', 'status': 'done'})


class CsvAcceptance(ApiTestCase):
    def setUp(self):
        super().setUp()
        self.seed(CSV_SEED)

    def csv_rows(self, url='/tasks.csv'):
        code, text = self.api.dispatch('GET', url)
        self.assertEqual(code, 200, url)
        self.assertIsInstance(text, str)
        return parse_csv(text)

    def test_header_rows_and_quoting(self):
        self.assertEqual(self.csv_rows(), EXPECTED_CSV)

    def test_priority_column_uses_effective_priority(self):
        self.assertEqual(self.csv_rows()[1][3], '3')
        self.assertEqual(self.csv_rows()[3][3], '5')

    def test_rows_follow_get_tasks_order_and_filters(self):
        for query in ['', '?sort=priority', '?sort=created', '?min_priority=2',
                      '?min_priority=2&sort=priority', '?sort=priority&min_priority=4']:
            with self.subTest(query=query):
                code, tasks = self.api.dispatch('GET', '/tasks' + query)
                self.assertEqual(code, 200)
                expected = [[str(task['id']), export_title(task['title']), task['status'],
                             str(task.get('priority', 3))] for task in tasks]
                self.assertEqual(self.csv_rows('/tasks.csv' + query)[1:], expected)

    def test_formula_prefix_for_each_special_character(self):
        for prefix in ['=', '+', '-', '@']:
            with self.subTest(prefix=prefix):
                api = TaskAPI()
                api.dispatch('POST', '/tasks', {'title': prefix + 'cmd'})
                rows = parse_csv(api.dispatch('GET', '/tasks.csv')[1])
                self.assertEqual(rows[1][1], "'" + prefix + 'cmd')
                self.assertEqual(api.dispatch('GET', '/tasks')[1][0]['title'], prefix + 'cmd')

    def test_empty_export_has_only_the_header(self):
        code, text = TaskAPI().dispatch('GET', '/tasks.csv')
        self.assertEqual(code, 200)
        self.assertEqual(parse_csv(text), [['id', 'title', 'status', 'priority']])

    def test_errors_match_get_tasks(self):
        for query in ['?sort=PRIORITY', '?sort=', '?min_priority=0', '?min_priority=x', '?sort=x&min_priority=2']:
            with self.subTest(query=query):
                self.assertEqual(self.api.dispatch('GET', '/tasks.csv' + query)[0], 400)
                self.assertEqual(self.api.dispatch('GET', '/tasks.csv' + query),
                                 self.api.dispatch('GET', '/tasks' + query))

    def test_non_get_methods_are_not_found(self):
        before = self.snapshot()
        for method in ['POST', 'PATCH', 'PUT', 'DELETE']:
            with self.subTest(method=method):
                self.assertEqual(self.api.dispatch(method, '/tasks.csv', {'title': 'x'}),
                                 (404, {'error': 'not found'}))
        self.assertEqual(self.snapshot(), before)


class ExistingBehaviourAcceptance(ApiTestCase):
    def test_post_without_new_fields_is_unchanged(self):
        self.assertEqual(self.api.dispatch('POST', '/tasks', {'title': 'One'}),
                         (201, {'id': 1, 'title': 'One', 'status': 'open'}))
        self.assertEqual(self.api.dispatch('POST', '/tasks', {'title': 'Two', 'status': 'done'}),
                         (201, {'id': 2, 'title': 'Two', 'status': 'done'}))
        self.assertEqual(self.get_tasks(), [{'id': 1, 'title': 'One', 'status': 'open'},
                                            {'id': 2, 'title': 'Two', 'status': 'done'}])

    def test_get_tasks_without_parameters_keeps_creation_order(self):
        self.seed(SEED)
        for url in ['/tasks', '/tasks?unused=yes']:
            with self.subTest(url=url):
                self.assertEqual(self.titles(url), ['A', 'B', 'C', 'D', 'E', 'F'])

    def test_invalid_title_and_status_are_still_refused(self):
        self.assertEqual(self.api.dispatch('POST', '/tasks', {'title': '   '}),
                         (400, {'error': 'title is required'}))
        self.assertEqual(self.api.dispatch('POST', '/tasks', {'title': 'x', 'status': 'closed'}),
                         (400, {'error': 'invalid status'}))
        self.assertEqual(self.get_tasks(), [])

    def test_unknown_routes_are_not_found(self):
        for method, url in [('GET', '/missing'), ('GET', '/tasks/1'), ('DELETE', '/tasks'),
                            ('PATCH', '/tasks'), ('PUT', '/tasks/1')]:
            with self.subTest(method=method, url=url):
                self.assertEqual(self.api.dispatch(method, url), (404, {'error': 'not found'}))


if __name__ == '__main__':
    unittest.main()
