from flask import request, Blueprint, request, jsonify, abort
from flask_jwt_extended import jwt_required, get_jwt_identity, get_jwt
from ..middleware.jwt_decorators import admin_required, json_validator, permission_required, user_required
from ..models import User, db, Post
from ..middleware.helpers import is_admin
from ..logging_config import logger
from sqlalchemy.exc import SQLAlchemyError
from ..middleware.helpers import post_schema


post_service_bp = Blueprint('post_service', __name__)


@post_service_bp.route('/users/<int:user_id>/posts', methods=['POST'])
@jwt_required()
@json_validator(post_schema)
def create_post():
    try:
        print("Request JSON:", request.get_json())
        current_user_id = get_jwt_identity()
        current_user = User.query.get(current_user_id)

        data = request.get_json()
        content = data.get('Content')
        image_base64 = data.get('Image_base64')

        post = Post(UserId=current_user_id, Content=content, Image_base64=image_base64)
        db.session.add(post)
        db.session.commit()

        msg = f"Post created by {current_user.Username}"
        logger.log(level=20, msg=msg)
        return jsonify({"status": "success", "message": msg}), 201

    except SQLAlchemyError as e:
        msg = f"Failed to create a post. \nError: {str(e)}"
        logger.log(level=40, msg=msg)
        return jsonify({'status': 'failed', 'message': msg}), 500

    except Exception as e:
        msg = f"Failed to create a post. \nError: {str(e)}"
        logger.log(level=40, msg=msg)
        return jsonify({'error': msg}), 500


@post_service_bp.route('/users/<int:user_id>/posts', methods=['GET'])
@jwt_required()
def get_all_posts():
    try:
        posts = Post.query.all()
        posts_data = [post.to_dict() for post in posts]

        return jsonify({"status": "success", "posts": posts_data}), 200

    except SQLAlchemyError as e:
        msg = f"Failed to retrieve posts. \nError: {str(e)}"
        logger.log(level=40, msg=msg)
        return jsonify({'status': 'failed', 'message': msg}), 500

    except Exception as e:
        msg = f"Failed to retrieve posts. \nError: {str(e)}"
        logger.log(level=40, msg=msg)
        return jsonify({'error': msg}), 500


@post_service_bp.route('/users/<int:user_id>/posts', methods=['GET'])
@jwt_required()
def get_post_by_id(user_id, post_id):
    try:
        post = Post.query.get(post_id)

        if not post:
            msg = f"Post Id:{post_id} does not found."
            logger.log(level=20, msg=msg)
            return jsonify({"status": "failed", "message": msg}), 404

        post_data = post.to_dict()
        return jsonify({"status": "success", "post": post_data}), 200

    except SQLAlchemyError as e:
        msg = f"Failed to retrieve post ID: {post_id}. \nError: {str(e)}"
        logger.log(level=40, msg=msg)
        return jsonify({'status': 'failed', 'message': msg}), 500

    except Exception as e:
        msg = f"Failed to retrieve post ID: {post_id}. \nError: {str(e)}"
        logger.log(level=40, msg=msg)
        return jsonify({'error': msg}), 500


@post_service_bp.route('/users/<int:user_id>/posts', methods=['PATCH'])
@jwt_required()
@json_validator(post_schema)
def update_post(user_id, post_id):
    try:
        current_user_id = get_jwt_identity()
        current_user = User.query.get(current_user_id)

        post = Post.query.get(post_id)
        if not post:
            msg = f"Post with ID {post_id} not found."
            logger.log(level=20, msg=msg)
            return jsonify({"status": "failed", "message": msg}), 404

        if post.UserId != current_user_id:
            msg = "You do not have permission to update this post."
            logger.log(level=40, msg=msg)
            return jsonify({"status": "failed", "message": msg}), 403

        data = request.get_json()
        content = data.get('Content')
        image_base64 = data.get('Image_base64')

        if content is not None:
            post.Content = content
        if image_base64 is not None:
            post.Image_base64 = image_base64

        db.session.commit()

        msg = f"Post with ID {post_id} updated by {current_user.Username}"
        logger.log(level=20, msg=msg)
        return jsonify({"status": "success", "message": msg}), 204

    except SQLAlchemyError as e:
        msg = f"Failed to update post with ID {post_id}. \nError: {str(e)}"
        logger.log(level=40, msg=msg)
        return jsonify({'status': 'failed', 'message': msg}), 500

    except Exception as e:
        msg = f"Failed to update post with ID {post_id}. \nError: {str(e)}"
        logger.log(level=40, msg=msg)
        return jsonify({'error': msg}), 500


@post_service_bp.route('/users/<int:user_id>/posts', methods=['DELETE'])
@jwt_required()
def delete_post(user_id, post_id):
    try:
        current_user_id = get_jwt_identity()
        current_user = User.query.get(current_user_id)
        print("current:", current_user_id)

        post = Post.query.get(post_id)
        is_admin_ = is_admin(current_user_id)
        print("is admin:", is_admin_)

        if not post:
            msg = f"Post Id:{post_id} does not exist"
            logger.log(level=20, msg=msg)
            return jsonify({"status": "failed", "message": msg}), 404

        if is_admin(current_user_id) is False or post.Author != current_user:
            msg = "Permission denied. You can only delete your own posts."
            logger.log(level=40, msg=msg)
            return jsonify({"status": "failed", "message": msg}), 403

        db.session.delete(post)
        db.session.commit()

        msg = f"Post ID:{post_id} deleted by {current_user.Username}"
        logger.log(level=20, msg=msg)
        return jsonify({"status": "success", "message": msg}), 204

    except SQLAlchemyError as e:
        msg = f"Failed to delete post ID: {post_id}. \nError: {str(e)}"
        logger.log(level=40, msg=msg)
        return jsonify({'status': 'failed', 'message': msg}), 500

    except Exception as e:
        msg = f"Failed to delete post ID: {post_id}. \nError: {str(e)}"
        logger.log(level=40, msg=msg)
        return jsonify({'error': msg}), 500


@post_service_bp.route('/users/<int:user_id>/posts', methods=['GET'])
@jwt_required()
def get_user_posts(user_id):
    try:
        user = User.query.filter_by(Id=user_id).first()
        if not user:
            msg = f"User Id:{user_id} does not exist"
            logger.log(level=20, msg=msg)
            return jsonify(None, {"status": "failed", "message": msg}), 404

        user_posts = user.Posts
        posts_data = [post.to_dict() for post in user_posts]

        return jsonify({"posts": posts_data}), 200

    except SQLAlchemyError as e:
        msg = f"Failed to retrieve posts for user ID: {user_id}. \nError: {str(e)}"
        logger.log(level=40, msg=msg)
        return jsonify({'status': 'failed', 'message': msg}), 500

    except Exception as e:
        msg = f"Failed to retrieve posts for user ID: {user_id}. \nError: {str(e)}"
        logger.log(level=40, msg=msg)
        return jsonify({'error': msg}), 500


