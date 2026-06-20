from flask import request
from flask_jwt_extended import create_access_token, get_jwt_identity, jwt_required
from flask_restx import Namespace, Resource, fields

from ..extensions import db
from ..models import User


auth_ns = Namespace("auth", description="Authentication endpoints")

register_model = auth_ns.model(
    "RegisterInput",
    {
        "username": fields.String(required=True),
        "email": fields.String(required=True),
        "password": fields.String(required=True),
    },
)

login_model = auth_ns.model(
    "LoginInput",
    {
        "username": fields.String(required=True),
        "password": fields.String(required=True),
    },
)

auth_response_model = auth_ns.model(
    "AuthResponse",
    {
        "access_token": fields.String,
        "user": fields.Raw,
    },
)


@auth_ns.route("/register")
class RegisterResource(Resource):
    @auth_ns.expect(register_model)
    @auth_ns.response(201, "User created", auth_response_model)
    def post(self):
        payload = request.get_json() or {}

        username = (payload.get("username") or "").strip()
        email = (payload.get("email") or "").strip().lower()
        password = payload.get("password") or ""

        if not username or not email or not password:
            return {"message": "username, email and password are required"}, 400

        if User.query.filter((User.username == username) | (User.email == email)).first():
            return {"message": "User with this username or email already exists"}, 409

        user = User(username=username, email=email)
        user.set_password(password)

        db.session.add(user)
        db.session.commit()

        token = create_access_token(identity=str(user.id))
        return {
            "access_token": token,
            "user": {"id": user.id, "username": user.username, "email": user.email},
        }, 201


@auth_ns.route("/login")
class LoginResource(Resource):
    @auth_ns.expect(login_model)
    @auth_ns.response(200, "Authenticated", auth_response_model)
    def post(self):
        payload = request.get_json() or {}
        username = (payload.get("username") or "").strip()
        password = payload.get("password") or ""

        user = User.query.filter_by(username=username).first()
        if user is None or not user.check_password(password):
            return {"message": "Invalid credentials"}, 401

        token = create_access_token(identity=str(user.id))
        return {
            "access_token": token,
            "user": {"id": user.id, "username": user.username, "email": user.email},
        }, 200


@auth_ns.route("/me")
class MeResource(Resource):
    @jwt_required()
    def get(self):
        user_id = int(get_jwt_identity())
        user = User.query.get(user_id)
        if user is None:
            return {"message": "User not found"}, 404

        return {"id": user.id, "username": user.username, "email": user.email}, 200
