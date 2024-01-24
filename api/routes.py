from flask import Flask, request, render_template, jsonify, make_response, session, url_for, Blueprint
from flask_jwt_extended import create_access_token, get_jwt_identity, jwt_required
from app import app

api = Blueprint('api', __name__)


@api.route("/token", methods=["POST"])
def create_token():
    email = request.json.get("email", None)
    password = request.json.get("password", None)
    if email != "test" or password != "test":
        return jsonify({"Message": "Incorrect email or password"}), 401

    access_token = create_access_token(identity=email)
    return jsonify(access_token=access_token)
