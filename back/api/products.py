"""商品接口：列表（支持分类、关键词、分页）与单个详情。

只读接口，不需要登录；SQL 全部参数化。
"""
from flask import Blueprint, current_app, jsonify, request

from db import db

bp = Blueprint("products", __name__, url_prefix="/api/products")

DEFAULT_LIMIT = 20
MAX_LIMIT = 50

# 分类展示顺序与导航栏一致，数据库按字母序排会变成“家具/家电/手机…”这类奇怪顺序
CATEGORY_ORDER = ["学习用品", "日用品", "衣服", "食品", "家具", "家电", "电脑", "鞋子", "手机"]

SELECT_FIELDS = "id, name, category, price, stock, image, description"


def _fail(status, message):
    return jsonify(code=status, msg=message), status


def _to_item(row):
    return {
        "id": row["id"],
        "name": row["name"],
        "category": row["category"],
        "price": float(row["price"]),
        "stock": row["stock"],
        "image": row["image"],
        "description": row["description"],
    }


def _int_arg(name, default, low, high):
    """读取并夹取整数查询参数，非法值直接抛 ValueError 交给调用方转 400。"""
    raw = request.args.get(name)
    if raw is None or raw == "":
        return default
    value = int(raw)
    return max(low, min(high, value))


@bp.get("")
def list_products():
    try:
        limit = _int_arg("limit", DEFAULT_LIMIT, 1, MAX_LIMIT)
        offset = _int_arg("offset", 0, 0, 10_000)
    except ValueError:
        return _fail(400, "limit / offset 需要是整数")

    category = (request.args.get("category") or "").strip()
    keyword = (request.args.get("q") or "").strip()

    where, params = [], []
    if category and category != "全部":
        where.append("category = %s")
        params.append(category)
    if keyword:
        # 关键词同时匹配名称与描述，% 和 _ 由 LIKE 转义，避免通配符注入
        safe = keyword.replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_")
        where.append("(name LIKE %s OR description LIKE %s)")
        params.extend([f"%{safe}%", f"%{safe}%"])

    clause = ("WHERE " + " AND ".join(where)) if where else ""

    try:
        with db.connection() as cnx:
            with cnx.cursor(dictionary=True) as cursor:
                cursor.execute(f"SELECT COUNT(*) AS total FROM products {clause}", tuple(params))
                total = cursor.fetchone()["total"]
                cursor.execute(
                    f"SELECT {SELECT_FIELDS} FROM products {clause} ORDER BY id LIMIT %s OFFSET %s",
                    tuple(params) + (limit, offset),
                )
                rows = cursor.fetchall()
    except Exception:
        current_app.logger.exception("查询商品列表失败")
        return _fail(500, "服务器内部错误，请稍后再试")

    return jsonify(
        code=200,
        total=total,
        limit=limit,
        offset=offset,
        items=[_to_item(row) for row in rows],
    )


@bp.get("/categories")
def list_categories():
    try:
        with db.connection() as cnx:
            with cnx.cursor(dictionary=True) as cursor:
                cursor.execute("SELECT category, COUNT(*) AS count FROM products GROUP BY category")
                rows = cursor.fetchall()
    except Exception:
        current_app.logger.exception("查询商品分类失败")
        return _fail(500, "服务器内部错误，请稍后再试")

    rows.sort(key=lambda r: (CATEGORY_ORDER.index(r["category"]) if r["category"] in CATEGORY_ORDER else 99, r["category"]))

    return jsonify(code=200, items=[{"name": r["category"], "count": r["count"]} for r in rows])


@bp.get("/<int:product_id>")
def get_product(product_id):
    try:
        with db.connection() as cnx:
            with cnx.cursor(dictionary=True) as cursor:
                cursor.execute(f"SELECT {SELECT_FIELDS} FROM products WHERE id = %s", (product_id,))
                row = cursor.fetchone()
    except Exception:
        current_app.logger.exception("查询商品详情失败")
        return _fail(500, "服务器内部错误，请稍后再试")

    if not row:
        return _fail(404, "商品不存在")
    return jsonify(code=200, item=_to_item(row))
