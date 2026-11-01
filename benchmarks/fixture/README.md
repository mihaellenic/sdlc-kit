# Task API fixture

Python standard library only. `TaskAPI.dispatch(method, url, body=None)` returns
`(status_code, JSON-compatible body)`. This is an in-process API core, not an HTTP server.

- `POST /tasks`: `{ "title": "Do something", "status": "open" }`; status defaults to open.
- `GET /tasks`: list tasks in creation order.
- Status values: `open`, `done`.
- No persistence, authentication, network calls, or package installation.

Run tests: `python3 -m unittest discover -s . -p 'test_*.py'`.
