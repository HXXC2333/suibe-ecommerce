"""Flask 应用工厂：注册蓝图、跨域、健康检查，并在构建后由 Flask 直接托管 Vue 页面。"""
from pathlib import Path

from flask import Flask, abort, jsonify, request, send_from_directory
from flask_cors import CORS

from api.auth import bp as auth_bp
from api.cart import bp as cart_bp
from api.products import bp as products_bp
from config import Config
from db import db


def create_app(config_object=Config):
    app = Flask(__name__, static_folder=None)
    app.config.from_object(config_object)
    app.json.ensure_ascii = False  # 返回中文而不是 \uXXXX

    CORS(
        app,
        supports_credentials=True,
        origins=app.config["CORS_ORIGINS"],
    )
    db.init_app(app)
    app.register_blueprint(auth_bp)
    app.register_blueprint(products_bp)
    app.register_blueprint(cart_bp)

    @app.get("/api/health")
    def health():
        try:
            db.ping()
            database = "up"
        except Exception:
            app.logger.exception("数据库健康检查失败")
            database = "down"
        return jsonify(code=200, status="ok", database=database)

    @app.after_request
    def add_security_headers(resp):
        resp.headers.setdefault("X-Content-Type-Options", "nosniff")
        resp.headers.setdefault("X-Frame-Options", "SAMEORIGIN")
        resp.headers.setdefault("Referrer-Policy", "strict-origin-when-cross-origin")
        return resp

    @app.errorhandler(413)
    def too_large(_e):
        return jsonify(code=413, msg="请求体过大"), 413

    _dist = Path(app.config["FRONT_DIST"])
    if app.config["SERVE_FRONTEND"] and (_dist / "index.html").exists():

        @app.get("/", defaults={"path": ""})
        @app.get("/<path:path>")
        def serve_frontend(path):
            # /api 开头的路径不归前端路由管
            if path.startswith("api/"):
                abort(404)
            candidate = _dist / path
            if path and candidate.is_file():
                return send_from_directory(_dist, path)
            # Vue Router 的 history 模式：未知路径统一回 index.html
            return send_from_directory(_dist, "index.html")

    else:

        @app.get("/")
        def index_hint():
            return jsonify(
                code=200,
                msg="后端已启动。开发模式请访问 http://localhost:8080；"
                    "生产模式请先在 front 目录执行 npm run build，再访问 http://localhost:5000",
            )

    @app.errorhandler(404)
    def not_found(_e):
        if request.path.startswith("/api/"):
            return jsonify(code=404, msg="接口不存在"), 404
        return jsonify(code=404, msg="页面不存在"), 404

    return app
