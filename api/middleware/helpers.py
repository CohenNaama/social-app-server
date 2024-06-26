from flask import jsonify, make_response
from ..models import User
import logging
from flask import abort

logger = logging.getLogger(__name__)


def is_admin(user_id):
    user = User.query.filter_by(Id=user_id).first()

    if user.Role_id == 1:
        return True
    else:
        logger.log(level=40, msg="Permission denied from is_admin. Admin only!")
        return


def log_and_abort(log_level, status_code, message):
    logger.log(level=log_level, msg=message)
    response = make_response(jsonify({"status": "failed", "message": message}), status_code)
    response.headers["Content-Type"] = "application/json"
    abort(response)


login_schema = {
    "type": "object",
    "properties": {
        "Username": {"type": "string"},
        "Password": {"type": "string"},
    },
    "required": ["Username", "Password"]
}

create_role_schema = {
    "type": "object",
    "properties": {
        "role_name": {"type": "string"}
    },
    "required": ["role_name"]
}

user_create_schema = {
    "type": "object",
    "properties": {
        "Username": {"type": "string"},
        "Email": {"type": "string", "format": "email"},
        "Password": {"type": "string"},
    },
    "required": ["Username", "Email", "Password"]
}


user_update_schema = {
    "type": "object",
    "properties": {
         "Password": {"type": "string"},
         "Email": {"type": "string", "format": "email"},

    },
    "required": []
}

post_schema = {
    "type": "object",
    "properties": {
        "Content": {"type": "string"},
        "Image_base64": {"type": "string"},
    },
    "required": ["Content"]
}

post_update_schema = {
    "type": "object",
    "properties": {
        "Content": {"type": "string"},
        "Image_base64": {"type": "string"},
    },
    "required": []
}

comment_schema = {
    "type": "object",
    "properties": {
        "Content": {"type": "string"},
    },
    "additionalProperties": False,
    "required": ["Content"]
}

profile_schema = {
    "type": "object",
    "properties": {
        "Bio": {"type": "string"},
        "Profile_picture": {"type": "string"},
        "Cover_photo": {"type": "string"},
        "Date_of_birth": {"type": "string", "format": "date"},
        "Gender": {"type": "string", "enum": ["MALE", "FEMALE", "OTHER"]},
        "User_id": {"type": "string"}
    },
    "additionalProperties": False,
    "required": []
}
