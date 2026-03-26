from gevent import monkey
from gevent.pywsgi import WSGIServer
monkey.patch_all()

import logging
import time
import uuid

from flask import Flask, Response, g, jsonify, render_template, request
from flask_cors import CORS
from flask_limiter import Limiter
from flask_limiter.util import get_remote_address
from prometheus_client import CONTENT_TYPE_LATEST, Counter, Histogram, generate_latest

from controllers.attendance_controller import attendance_api
from config import config
from logging_config import configure_logging

configure_logging()
logger = logging.getLogger(__name__)

app = Flask(__name__)
app.config["JSON_SORT_KEYS"] = False

CORS(
    app,
    origins=config.CORS_ALLOWED_ORIGINS,
    methods=["GET", "POST", "OPTIONS"],
    allow_headers=["Content-Type", "Authorization", "X-Request-ID"],
)

limiter = Limiter(
    key_func=get_remote_address,
    app=app,
    default_limits=[config.RATE_LIMIT_PER_MINUTE],
    storage_uri="memory://",
)

REQUEST_COUNT = Counter("http_requests_total", "Total HTTP requests", ["method", "endpoint", "status"])
REQUEST_LATENCY = Histogram("http_request_duration_seconds", "HTTP request duration", ["endpoint"])

app.register_blueprint(attendance_api, url_prefix='/api')


@app.before_request
def before_request() -> None:
    g.request_id = request.headers.get("X-Request-ID", str(uuid.uuid4()))
    g.request_start = time.perf_counter()


@app.after_request
def after_request(response):
    duration = time.perf_counter() - g.get("request_start", time.perf_counter())
    endpoint = request.endpoint or "unknown"
    REQUEST_COUNT.labels(request.method, endpoint, response.status_code).inc()
    REQUEST_LATENCY.labels(endpoint).observe(duration)

    response.headers["X-Request-ID"] = g.request_id
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["X-Frame-Options"] = "DENY"
    response.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"
    response.headers["Permissions-Policy"] = "geolocation=(), camera=(), microphone=()"
    response.headers["Content-Security-Policy"] = "default-src 'self' https://cdn.tailwindcss.com; img-src 'self' data:; script-src 'self' 'unsafe-inline' https://cdn.tailwindcss.com; style-src 'self' 'unsafe-inline'; connect-src 'self';"

    logger.info(
        "request completed",
        extra={
            "request_id": g.request_id,
            "method": request.method,
            "path": request.path,
            "status": response.status_code,
            "duration_ms": round(duration * 1000, 2),
        },
    )
    return response


@app.route('/health/live', methods=['GET'])
def health_live():
    return jsonify({"status": "ok", "check": "live"}), 200


@app.route('/health/ready', methods=['GET'])
def health_ready():
    return jsonify({"status": "ok", "check": "ready"}), 200


@app.route('/metrics', methods=['GET'])
def metrics():
    return Response(generate_latest(), mimetype=CONTENT_TYPE_LATEST)

@app.route('/docente')
def docente_dashboard():
    return render_template('docente/index.html')

@app.route('/')
def index():
    return jsonify({
        "status": "Servicio de Asistencia QR Activo",
        "app_name": config.APP_NAME,
        "version": config.APP_VERSION,
        "environment": config.APP_ENV,
    })

if __name__ == '__main__':

    host = '0.0.0.0'
    port = 5000
    http_server = WSGIServer((host, port), app)
    logger.info("Servidor Gevent iniciado en http://%s:%s", host, port)
    http_server.serve_forever()
    