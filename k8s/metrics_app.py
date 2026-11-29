import hmac
import os
from flask import request, abort
from prometheus_client import Counter, make_wsgi_app
from werkzeug.middleware.dispatcher import DispatcherMiddleware
from app import create_app

app = create_app()
app.config["MAX_CONTENT_LENGTH"] = 16384
requests_total = Counter("student_http_requests_total", "HTTP requests", ["method", "status"])

@app.before_request
def protect_records():
    if request.path.startswith("/students"):
        expected = os.environ.get("API_TOKEN", "")
        supplied = request.headers.get("Authorization", "")
        if not expected or not hmac.compare_digest(supplied, "Bearer " + expected):
            abort(401)

@app.after_request
def record_request(response):
    requests_total.labels(request.method, str(response.status_code)).inc()
    return response

application = DispatcherMiddleware(app, {"/metrics": make_wsgi_app()})
