"""购物车接口：必须登录（Flask session）。

设计要点
- 购物车存在数据库里（cart_items），刷新/换设备都在，不依赖前端 localStorage；
- 表上有 (user_id, product_id) 唯一索引，同一商品重复加购只累加数量；
- 数量一律夹在 1..stock 之间，越界返回 400，避免超卖和脏数据；
- 每次写操作都返回完整购物车（items + 合计），前端不用自己推算。
"""
from flask import Blueprint, current_app, jsonify, request, session

from db import db

bp = Blueprint("cart", __name__, url_prefix="/api/cart")

MAX_QUANTITY = 99

CART_SQL = """
SELECT c.id, c.quantity, p.id AS product_id, p.name, p.price, p.stock, p.image, p.category
FROM cart_items c
JOIN products p ON p.id = c.product_id
WHERE c.user_id = %s
ORDER BY c.id
"""


def _fail(status, message):
    return jsonify(code=status, msg=message), status


def _user_id():
    return session.get("user_id")


def _login_required():
    return _fail(401, "请先登录")


def _load_cart(cnx, user_id):
    """返回 (items, 总件数, 总金额)，金额按 Decimal 计算后保留两位。"""
    with cnx.cursor(dictionary=True) as cursor:
        cursor.execute(CART_SQL, (user_id,))
        rows = cursor.fetchall()

    items = []
    total_quantity = 0
    total_amount = 0
    for row in rows:
        subtotal = row["price"] * row["quantity"]
        total_quantity += row["quantity"]
        total_amount += subtotal
        items.append(
            {
                "id": row["id"],
                "product_id": row["product_id"],
                "name": row["name"],
                "category": row["category"],
                "image": row["image"],
                "price": float(row["price"]),
                "stock": row["stock"],
                "quantity": row["quantity"],
                "subtotal": round(float(subtotal), 2),
            }
        )

    return items, total_quantity, round(float(total_amount), 2)


def _cart_response(cnx, user_id, message=None, status=200):
    items, total_quantity, total_amount = _load_cart(cnx, user_id)
    payload = dict(
        code=200,
        items=items,
        total_quantity=total_quantity,
        total_amount=total_amount,
    )
    if message:
        payload["msg"] = message
    return jsonify(payload), status


def _read_quantity(default=None):
    """读取请求体里的 quantity，返回 (quantity, error)。"""
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        return None, _fail(400, "请求格式不正确，需要 JSON")
    raw = data.get("quantity", default)
    if raw is None:
        return None, _fail(400, "缺少 quantity")
    try:
        quantity = int(raw)
    except (TypeError, ValueError):
        return None, _fail(400, "quantity 需要是整数")
    return quantity, None


@bp.get("")
def get_cart():
    user_id = _user_id()
    if not user_id:
        return _login_required()
    try:
        with db.connection() as cnx:
            return _cart_response(cnx, user_id)
    except Exception:
        current_app.logger.exception("读取购物车失败")
        return _fail(500, "服务器内部错误，请稍后再试")


@bp.post("")
def add_to_cart():
    user_id = _user_id()
    if not user_id:
        return _login_required()

    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        return _fail(400, "请求格式不正确，需要 JSON")
    try:
        product_id = int(data.get("product_id"))
    except (TypeError, ValueError):
        return _fail(400, "product_id 需要是整数")

    quantity, error = _read_quantity(default=1)
    if error:
        return error
    if quantity < 1:
        return _fail(400, "数量至少为 1")

    try:
        with db.connection() as cnx:
            with cnx.cursor(dictionary=True) as cursor:
                cursor.execute("SELECT id, stock FROM products WHERE id = %s", (product_id,))
                product = cursor.fetchone()
            if not product:
                return _fail(404, "商品不存在")
            if product["stock"] <= 0:
                return _fail(400, "商品已售罄")

            with cnx.cursor(dictionary=True) as cursor:
                cursor.execute(
                    "SELECT quantity FROM cart_items WHERE user_id = %s AND product_id = %s",
                    (user_id, product_id),
                )
                existing = cursor.fetchone()

            current = existing["quantity"] if existing else 0
            target = min(current + quantity, product["stock"], MAX_QUANTITY)
            if target <= current and existing:
                return _fail(400, f"最多只能买 {min(product['stock'], MAX_QUANTITY)} 件")
            message = "已加入购物车"
            if target < current + quantity:
                message = f"库存有限，已按 {target} 件加入购物车"

            if existing:
                with cnx.cursor() as cursor:
                    cursor.execute(
                        "UPDATE cart_items SET quantity = %s WHERE user_id = %s AND product_id = %s",
                        (target, user_id, product_id),
                    )
            else:
                with cnx.cursor() as cursor:
                    cursor.execute(
                        "INSERT INTO cart_items (user_id, product_id, quantity) VALUES (%s, %s, %s)",
                        (user_id, product_id, target),
                    )
            cnx.commit()
            return _cart_response(cnx, user_id, message=message)
    except Exception:
        current_app.logger.exception("加入购物车失败")
        return _fail(500, "服务器内部错误，请稍后再试")


@bp.put("/<int:item_id>")
def update_cart_item(item_id):
    user_id = _user_id()
    if not user_id:
        return _login_required()

    quantity, error = _read_quantity()
    if error:
        return error

    try:
        with db.connection() as cnx:
            with cnx.cursor(dictionary=True) as cursor:
                cursor.execute(
                    "SELECT c.id, p.stock FROM cart_items c JOIN products p ON p.id = c.product_id "
                    "WHERE c.id = %s AND c.user_id = %s",
                    (item_id, user_id),
                )
                row = cursor.fetchone()
            if not row:
                return _fail(404, "购物车里没有这件商品")

            if quantity <= 0:
                with cnx.cursor() as cursor:
                    cursor.execute(
                        "DELETE FROM cart_items WHERE id = %s AND user_id = %s", (item_id, user_id)
                    )
                cnx.commit()
                return _cart_response(cnx, user_id, message="已移除")

            target = min(quantity, row["stock"], MAX_QUANTITY)
            with cnx.cursor() as cursor:
                cursor.execute(
                    "UPDATE cart_items SET quantity = %s WHERE id = %s AND user_id = %s",
                    (target, item_id, user_id),
                )
            cnx.commit()
            message = "数量已更新" if target == quantity else f"库存有限，已调整为 {target} 件"
            return _cart_response(cnx, user_id, message=message)
    except Exception:
        current_app.logger.exception("更新购物车失败")
        return _fail(500, "服务器内部错误，请稍后再试")


@bp.delete("/<int:item_id>")
def remove_cart_item(item_id):
    user_id = _user_id()
    if not user_id:
        return _login_required()
    try:
        with db.connection() as cnx:
            with cnx.cursor() as cursor:
                cursor.execute("DELETE FROM cart_items WHERE id = %s AND user_id = %s", (item_id, user_id))
                deleted = cursor.rowcount
            cnx.commit()
            if not deleted:
                return _fail(404, "购物车里没有这件商品")
            return _cart_response(cnx, user_id, message="已移除")
    except Exception:
        current_app.logger.exception("删除购物车商品失败")
        return _fail(500, "服务器内部错误，请稍后再试")


@bp.delete("")
def clear_cart():
    user_id = _user_id()
    if not user_id:
        return _login_required()
    try:
        with db.connection() as cnx:
            with cnx.cursor() as cursor:
                cursor.execute("DELETE FROM cart_items WHERE user_id = %s", (user_id,))
            cnx.commit()
            return _cart_response(cnx, user_id, message="购物车已清空")
    except Exception:
        current_app.logger.exception("清空购物车失败")
        return _fail(500, "服务器内部错误，请稍后再试")
