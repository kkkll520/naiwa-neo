import os
from datetime import datetime, timedelta, timezone

from dotenv import load_dotenv
from flask import Flask, jsonify, request, session
from flask.json.provider import DefaultJSONProvider
from flask_cors import CORS
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy import or_
from sqlalchemy.exc import IntegrityError
from werkzeug.security import check_password_hash, generate_password_hash

load_dotenv()


class Utf8JSONProvider(DefaultJSONProvider):
    ensure_ascii = False

    def response(self, *args, **kwargs):
        resp = super().response(*args, **kwargs)
        resp.headers["Content-Type"] = "application/json; charset=utf-8"
        return resp


app = Flask(
    __name__,
    instance_path=os.path.join(os.path.dirname(os.path.abspath(__file__)), "instance"),
)
app.json = Utf8JSONProvider(app)
app.config.update(
    SECRET_KEY=os.getenv("SECRET_KEY", "dev-only-change-me"),
    SQLALCHEMY_DATABASE_URI=os.getenv("DATABASE_URL", "sqlite:///site.db"),
    SQLALCHEMY_TRACK_MODIFICATIONS=False,
    PERMANENT_SESSION_LIFETIME=timedelta(days=7),
    SESSION_COOKIE_HTTPONLY=True,
    SESSION_COOKIE_SAMESITE="Lax",
    SESSION_COOKIE_SECURE=os.getenv("COOKIE_SECURE", "0") == "1",
)

os.makedirs(app.instance_path, exist_ok=True)

cors_origins = [
    origin.strip()
    for origin in os.getenv(
        "CORS_ORIGINS", "http://localhost:5173,http://127.0.0.1:5173"
    ).split(",")
    if origin.strip()
]
CORS(app, resources={r"/api/*": {"origins": cors_origins}}, supports_credentials=True)

db = SQLAlchemy(app)


class User(db.Model):
    __tablename__ = "users"

    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(30), unique=True, nullable=False, index=True)
    password_hash = db.Column(db.String(255), nullable=False)
    created_at = db.Column(
        db.DateTime(timezone=True),
        nullable=False,
        default=lambda: datetime.now(timezone.utc),
    )

    def to_dict(self):
        return {"id": self.id, "username": self.username}


class Card(db.Model):
    __tablename__ = "cards"

    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(100), nullable=False, index=True)
    description = db.Column(db.Text, nullable=False, default="")
    image = db.Column(db.String(255), nullable=False, default="")
    category = db.Column(db.String(20), nullable=False, default="grid", index=True)

    def to_dict(self):
        return {
            "id": self.id,
            "title": self.title,
            "description": self.description,
            "image": self.image,
            "category": self.category,
        }


def seed_cards():
    if db.session.query(Card).count() > 0:
        return

    featured = [
        ("哈利波特", "？？？？？", "2.png", "#e86a4a"),
        ("点赞", "？？？", "21.jpg", "#2c3675"),
        ("洛丽塔", "？？？？", "22.jpg", "#353294"),
        ("抱枕", "？？？", "23.jpg", "#417744"),
        ("蓝熊", "？", "24.jpg", "#2a794a"),
    ]
    grid = [
        ("奶娃", "1.png"),
        ("哈哈哈", "5.png"),
        ("不知道写啥了", "7.png"),
        ("哈哈哈", "8.png"),
        ("哈哈哈", "9.png"),
        ("哈哈哈", "10.png"),
        ("哈哈哈", "11.png"),
        ("哈哈哈", "13.png"),
        ("哈哈哈", "12.png"),
        ("哈哈哈", "14.png"),
        ("哈哈哈", "15.png"),
        ("哈哈哈", "16.png"),
        ("哈哈哈", "17.png"),
        ("哈哈哈", "18.png"),
        ("哈哈哈", "19.jpg"),
        ("哈哈哈", "20.jpg"),
    ]

    db.session.add_all(
        [
            Card(
                title=title,
                description=subtitle,
                image=image,
                category="featured",
            )
            for title, subtitle, image, _tone in featured
        ]
        + [
            Card(
                title=title,
                description="点开后看到的简介",
                image=image,
                category="grid",
            )
            for title, image in grid
        ]
    )
    db.session.commit()


with app.app_context():
    db.create_all()
    seed_cards()


def error_response(message, status):
    return jsonify({"msg": message}), status


def request_data():
    data = request.get_json(silent=True)
    return data if isinstance(data, dict) else {}


@app.route("/")
def index():
    return jsonify({"ok": True, "service": "backend", "msg": "Flask 后端运行中"})


@app.route("/api/Register", methods=["POST"])
def register():
    data = request_data()
    username = data.get("username")
    password = data.get("password")

    if not isinstance(username, str) or not isinstance(password, str):
        return error_response("账号和密码格式不正确", 400)

    username = username.strip()
    if not 2 <= len(username) <= 30:
        return error_response("账号长度需要为 2～30 个字符", 400)
    if not 8 <= len(password) <= 72:
        return error_response("密码长度需要为 8～72 个字符", 400)

    existing_user = db.session.scalar(db.select(User).where(User.username == username))
    if existing_user:
        return error_response("该账号已注册，请直接登录", 409)

    user = User(username=username, password_hash=generate_password_hash(password))
    db.session.add(user)
    try:
        db.session.commit()
    except IntegrityError:
        db.session.rollback()
        return error_response("该账号已注册，请直接登录", 409)

    return jsonify({"msg": "注册成功", "user": user.to_dict()}), 201


@app.route("/api/Login", methods=["POST"])
def login():
    data = request_data()
    username = data.get("username")
    password = data.get("password")

    if not isinstance(username, str) or not isinstance(password, str):
        return error_response("账号或密码错误", 401)

    user = db.session.scalar(db.select(User).where(User.username == username.strip()))
    if not user or not check_password_hash(user.password_hash, password):
        return error_response("账号或密码错误", 401)

    session.clear()
    session.permanent = True
    session["user_id"] = user.id
    return jsonify({"msg": "登录成功", "user": user.to_dict()})


@app.route("/api/auth/status", methods=["GET"])
def auth_status():
    user_id = session.get("user_id")
    user = db.session.get(User, user_id) if isinstance(user_id, int) else None
    if not user:
        session.clear()
        return jsonify({"authenticated": False, "user": None})

    return jsonify({"authenticated": True, "user": user.to_dict()})


@app.route("/api/logout", methods=["POST"])
def logout():
    session.clear()
    return jsonify({"msg": "已退出登录"})


@app.route("/api/search", methods=["POST"])
def search():
    keyword = request_data().get("keyword", "")
    if not isinstance(keyword, str):
        return error_response("搜索关键词格式不正确", 400)

    keyword = keyword.strip()
    if len(keyword) > 50:
        return error_response("搜索关键词不能超过 50 个字符", 400)
    if not keyword:
        return jsonify({"keyword": "", "count": 0, "results": []})

    title_match = Card.title.contains(keyword, autoescape=True)
    description_match = Card.description.contains(keyword, autoescape=True)
    statement = (
        db.select(Card)
        .where(or_(title_match, description_match))
        .order_by(Card.id.asc())
        .limit(20)
    )
    cards = db.session.scalars(statement).all()

    return jsonify(
        {
            "keyword": keyword,
            "count": len(cards),
            "results": [card.to_dict() for card in cards],
        }
    )


if __name__ == "__main__":
    app.run(debug=True, port=int(os.getenv("PORT", "5001")))
