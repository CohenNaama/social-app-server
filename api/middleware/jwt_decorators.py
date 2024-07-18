from flask_jwt_extended import get_jwt
from flask_jwt_extended import verify_jwt_in_request, jwt_required, get_jwt_identity
from flask import jsonify, request, abort, current_app
from functools import wraps
import jsonschema
from jsonschema import validate
from ..models import Message
from ..logging_config import logger
import logging


def admin_required():
    def wrapper(fn):
        @wraps(fn)
        def decorator(*args, **kwargs):
            try:

                verify_jwt_in_request()
                claims = get_jwt()

                if claims['Role'] and claims['Role'] == 'Admin':
                    return fn(*args, **kwargs)

                else:
                    msg = 'Permission denied. Admins only!'
                    logger.log(level=40, msg=msg)
                    return jsonify(msg=msg), 403

            except Exception as e:
                logger.log(level=40, msg=f'Error in admin_required decorator: {str(e)}')
                return jsonify(msg="Internal Server Error"), 500

        return decorator

    return wrapper


def user_required():
    def wrapper(fn):
        @wraps(fn)
        def decorator(*args, **kwargs):
            try:
                verify_jwt_in_request()
                claims = get_jwt()

                user_id_from_request = str(request.view_args.get('user_id'))

                if claims['UserId'] and claims['UserId'] == user_id_from_request:
                    # kwargs['user_id_from_request'] = user_id_from_request
                    return fn(*args, **kwargs)

                else:
                    msg = 'Permission denied. You are unauthorized to access!'
                    logger.log(level=40, msg=msg)
                    return jsonify(msg=msg), 403

            except Exception as e:
                logger.log(level=40, msg=f'Error in user_required decorator: {str(e)}')
                return jsonify(msg="Internal Server Error."), 500

        return decorator

    return wrapper



def permission_required():
    def wrapper(fn):
        @wraps(fn)
        def decorator(*args, **kwargs):
            try:
                verify_jwt_in_request()
                claims = get_jwt()

                user_id_from_request = int(request.view_args.get('user_id'))

                if (claims['UserId'] and claims['UserId'] == str(user_id_from_request) or claims['Role']
                        and claims['Role'] == 'Admin'):
                    return fn(*args, **kwargs)
                else:
                    msg = "Permission denied. You can only update your own information or you must be an admin."
                    logger.log(level=40, msg=msg)
                    return jsonify(msg=msg), 403

            except Exception as e:
                logger.log(level=40, msg=f'Error in permission_required decorator: {str(e)}')
                return jsonify(msg="Internal Server Error"), 500

        return decorator

    return wrapper


def post_update_decorator():
    def wrapper(fn):
        @wraps(fn)
        def decorator(*args, **kwargs):
            try:
                verify_jwt_in_request()
                claims = get_jwt()

                post_id = kwargs.get('post_id')

                from ..models import Post
                post = Post.query.get(post_id)

                if not post:
                    msg = f"Post ID:{post_id} not found."
                    logger.log(level=40, msg=msg)
                    return jsonify({"status": "failed", "message": msg}), 404

                if claims['UserId'] and claims['UserId'] == str(post.UserId):
                    return fn(*args, **kwargs)
                else:
                    msg = 'Permission denied. You are unauthorized to access!'
                    logger.log(level=40, msg=msg)
                    return jsonify(msg=msg), 403

            except Exception as e:
                logger.log(level=40, msg=f'Error in post_owner_required decorator: {str(e)}')
                return jsonify(msg="Internal Server Error"), 500

        return decorator

    return wrapper


def post_delete_decorator():
    def wrapper(fn):
        @wraps(fn)
        def decorator(*args, **kwargs):
            try:
                verify_jwt_in_request()
                claims = get_jwt()

                post_id = kwargs.get('post_id')

                from ..models import Post
                post = Post.query.get(post_id)

                if not post:
                    msg = f"Post ID:{post_id} not found."
                    logger.log(level=40, msg=msg)
                    return jsonify({"status": "failed", "message": msg}), 404

                if ((claims['UserId'] and claims['UserId'] == str(post.UserId))
                        or (claims['Role'] and claims['Role'] == 'Admin')):
                    return fn(*args, **kwargs)
                else:
                    msg = 'Permission denied. You are unauthorized to access!'
                    logger.log(level=40, msg=msg)
                    return jsonify(msg=msg), 403

            except Exception as e:
                logger.log(level=40, msg=f'Error in post_owner_required decorator: {str(e)}')
                return jsonify(msg="Internal Server Error"), 500

        return decorator

    return wrapper


def comment_update_decorator():
    def wrapper(fn):
        @wraps(fn)
        def decorator(*args, **kwargs):
            try:
                verify_jwt_in_request()
                claims = get_jwt()
                current_user_id = claims['UserId']
                comment_id = kwargs.get('comment_id')

                from ..models import Comment
                comment = Comment.query.get(comment_id)

                if not comment:
                    msg = f"Comment ID:{comment_id} not found."
                    logger.log(level=40, msg=msg)
                    return jsonify({"status": "failed", "message": msg}), 404

                if str(current_user_id) == str(comment.UserId):
                    return fn(*args, **kwargs)
                else:
                    msg = 'Permission denied. You are unauthorized to delete this comment!'
                    logger.log(level=40, msg=msg)
                    return jsonify(msg=msg), 403

            except Exception as e:
                logger.log(level=40, msg=f'Error in comment_update_decorator: {str(e)}')
                return jsonify(msg="Internal Server Error"), 500

        return decorator

    return wrapper


def comment_delete_decorator():
    def wrapper(fn):
        @wraps(fn)
        def decorator(*args, **kwargs):
            try:
                verify_jwt_in_request()
                claims = get_jwt()

                current_user_id = claims['UserId']

                comment_id = kwargs.get('comment_id')

                from ..models import Comment
                comment = Comment.query.get(comment_id)

                if not comment:
                    msg = f"Comment ID:{comment_id} not found."
                    logger.log(level=40, msg=msg)
                    return jsonify({"status": "failed", "message": msg}), 404

                if str(current_user_id) == str(comment.UserId) or (claims['Role'] and claims['Role'] == 'Admin'):
                    return fn(*args, **kwargs)
                else:
                    msg = 'Permission denied. You are unauthorized to delete this comment!'
                    logger.log(level=40, msg=msg)
                    return jsonify(msg=msg), 403

            except Exception as e:
                logger.log(level=40, msg=f'Error in comment_delete_decorator: {str(e)}')
                return jsonify(msg="Internal Server Error"), 500

        return decorator

    return wrapper


def json_validator(schema):
    def decorator(func):
        @wraps(func)
        def wrapper(*args, **kwargs):
            try:
                validate(request.json, schema)
            except jsonschema.ValidationError as e:
                msg = "Error: Invalid JSON data"
                logger.log(level=40, msg=msg)
                return jsonify({"message": msg, "details": e.message}), 400

            return func(*args, **kwargs)
        return wrapper
    return decorator
