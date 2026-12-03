"""注册 / 登录 / 退出 / 当前用户 接口。

所有 SQL 都用参数化查询（%s 占位符），不再把用户输入拼进 SQL 字符串。
"""
import re

from flask import Blueprint, current_app, jsonify, request, session
from mysql.connector import IntegrityError
from werkzeug.security import check_password_hash, generate_password_hash

from db import db

bp = Blueprint("auth", __name__, url_prefix="/api")

USERNAME_RE = re.compile(r"^[A-Za-z0-9_\u4e00-\u9fa5.-]{3,32}$")
MIN_PASSWORD_LEN = 6
MAX_PASSWORD_LEN = 64


def _fail(status, message):
    return jsonify(code=status, msg=message), status


def _read_credentials():
    """读取并校验请求体，返回 (username, password, error_response)。"""
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        return None, None, _fail(400, "请求格式不正确，需要 JSON")

    username = str(data.get("username") or "").strip()
    password = str(data.get("password") or "")

    if not USERNAME_RE.fullmatch(username):
        return None, None, _fail(400, "用户名需为 3-32 位字母、数字、下划线、点或中文")
    if not (MIN_PASSWORD_LEN <= len(password) <= MAX_PASSWORD_LEN):
        return None, None, _fail(400, f"密码长度需为 {MIN_PASSWORD_LEN}-{MAX_PASSWORD_LEN} 位")
    return username, password, None


@bp.post("/register")
def register():
    username, password, error = _read_credentials()
    if error:
        return error

    password_hash = generate_password_hash(password)
    try:
        with db.connection() as cnx:
            with cnx.cursor() as cursor:
                cursor.execute("SELECT id FROM users WHERE user_name = %s", (username,))
                if cursor.fetchone():
                    return _fail(409, "用户名已存在，请更换一个")
                cursor.execute(
                    "INSERT INTO users (user_name, password) VALUES (%s, %s)",
                    (username, password_hash),
                )
            cnx.commit()
    except IntegrityError:
        # 唯一索引兜底：并发注册同名时由数据库拦下
        return _fail(409, "用户名已存在，请更换一个")
    except Exception:
        current_app.logger.exception("注册失败")
        return _fail(500, "服务器内部错误，请稍后再试")

    return jsonify(code=200, msg="注册成功，请登录"), 201


@bp.post("/login")
def login():
    username, password, error = _read_credentials()
    if error:
        return error

    try:
        with db.connection() as cnx:
            with cnx.cursor(dictionary=True) as cursor:
                cursor.execute(
                    "SELECT id, user_name, password FROM users WHERE user_name = %s",
                    (username,),
                )
                user = cursor.fetchone()
    except Exception:
        current_app.logger.exception("登录查询失败")
        return _fail(500, "服务器内部错误，请稍后再试")

    if not user or not check_password_hash(user["password"], password):
        # 统一提示，避免暴露“用户名是否存在”
        return _fail(401, "用户名或密码错误")

    session.clear()
    session["user_id"] = user["id"]
    session["user_name"] = user["user_name"]
    return jsonify(code=200, msg="登录成功", user={"id": user["id"], "username": user["user_name"]})


@bp.post("/logout")
def logout():
    session.clear()
    return jsonify(code=200, msg="已退出登录")


@bp.get("/me")
def me():
    user_id = session.get("user_id")
    if not user_id:
        return _fail(401, "未登录")
    return jsonify(code=200, user={"id": user_id, "username": session.get("user_name", "")})
