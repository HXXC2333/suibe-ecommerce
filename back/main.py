"""启动入口。

开发（两个终端）:
    后端: python main.py            -> http://localhost:5000
    前端: cd ../front && npm run serve -> http://localhost:8080

生产（单端口）:
    cd ../front && npm run build
    cd ../back  && python main.py   -> http://localhost:5000 就是完整网站
"""
import os

from app import create_app

app = create_app()

if __name__ == "__main__":
    host = os.getenv("HOST", "0.0.0.0")  # 监听 0.0.0.0，同一局域网的其他设备也能访问
    port = int(os.getenv("PORT", "5000"))
    debug = os.getenv("FLASK_DEBUG", "0") == "1"
    app.run(host=host, port=port, debug=debug)
