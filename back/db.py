"""数据库访问层：连接池 + 上下文管理器，避免全局单连接在多线程下串数据。"""
from contextlib import contextmanager

import mysql.connector
from mysql.connector import pooling


class Database:
    def __init__(self):
        self._pool = None

    def init_app(self, app):
        cfg = app.config
        self._pool = pooling.MySQLConnectionPool(
            pool_name="suibe_pool",
            pool_size=cfg["DB_POOL_SIZE"],
            pool_reset_session=True,
            host=cfg["DB_HOST"],
            port=cfg["DB_PORT"],
            user=cfg["DB_USER"],
            password=cfg["DB_PASSWORD"],
            database=cfg["DB_NAME"],
            charset="utf8mb4",
            autocommit=False,
        )
        app.logger.info(
            "MySQL 连接池已初始化: %s@%s:%s/%s (pool_size=%s)",
            cfg["DB_USER"], cfg["DB_HOST"], cfg["DB_PORT"], cfg["DB_NAME"], cfg["DB_POOL_SIZE"],
        )

    @property
    def ready(self):
        return self._pool is not None

    @contextmanager
    def connection(self):
        """with db.connection() as cnx: 用完自动归还连接池。"""
        if self._pool is None:
            raise RuntimeError("数据库连接池尚未初始化")
        cnx = self._pool.get_connection()
        try:
            yield cnx
        finally:
            cnx.close()

    def ping(self):
        with self.connection() as cnx:
            cnx.ping(reconnect=True, attempts=1, delay=0)
        return True


db = Database()
