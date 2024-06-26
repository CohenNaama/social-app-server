from datetime import datetime
from flask import request, Blueprint, request, jsonify, abort
from flask_jwt_extended import jwt_required, get_jwt_identity, get_jwt
from ..middleware.jwt_decorators import (json_validator, permission_required, user_required, post_update_decorator,
                                         post_delete_decorator)
from ..models import User, db, Post, Like, Comment
from ..logging_config import logger
from sqlalchemy.exc import SQLAlchemyError
from ..middleware.helpers import post_schema, post_update_schema
from ..utilities.query_utils import paginate_query
from sqlalchemy import desc

post_service_bp = Blueprint('post_service', __name__)


@post_service_bp.route('/users/<int:user_id>/posts', methods=['POST'])
@jwt_required()
@json_validator(post_schema)
def create_post(user_id):
    try:
        current_user = User.query.get(user_id)

        data = request.get_json()
        content = data.get('Content')
        image_base64 = data.get('Image_base64', None)
        current_time = datetime.utcnow()

        post = Post(UserId=user_id, Content=content, Image_base64=image_base64, Date_posted=current_time)
        db.session.add(post)
        db.session.commit()

        msg = f"Post created by {current_user.Username}"
        logger.log(level=20, msg=msg)
        return jsonify({
            "status": "success",
            "message": msg,
            "post": {
                "Id": post.Id,
                "UserId": post.UserId,
                'Username': post.username,
                "Content": post.Content,
                "Image_base64": post.Image_base64,
                "Date_posted": post.Date_posted.isoformat(),
            }
        }), 201

    except SQLAlchemyError as e:
        msg = f"Failed to create a post. \nError: {str(e)}"
        logger.log(level=40, msg=msg)
        return jsonify({'status': 'failed', 'message': msg}), 500

    except Exception as e:
        msg = f"Failed to create a post. \nError: {str(e)}"
        logger.log(level=40, msg=msg)
        return jsonify({'error': msg}), 500


@post_service_bp.route('/posts', methods=['GET'])
@jwt_required()
def endless_scroll_posts():
    try:
        sort_field = request.args.get('sort_field', 'Date_posted')
        sort_order = request.args.get('sort_order', 'desc')
        filter_field = request.args.get('filter_field', None)
        filter_value = request.args.get('filter_value', None)
        page = request.args.get('page', 1, type=int)
        limit = request.args.get('limit', 5, type=int)

        starting_point = (page - 1) * limit

        posts_query = Post.query

        if sort_field:
            sort_order = sort_order.lower()
            sort_column = getattr(Post, sort_field, None)
            if sort_column:
                posts_query = posts_query.order_by(sort_column.asc() if sort_order == 'asc' else sort_column.desc())

        if filter_field and filter_value:
            filter_column = getattr(Post, filter_field, None)
            if filter_column:
                posts_query = posts_query.filter(filter_column == filter_value)

        user_id = get_jwt_identity()
        posts = posts_query.offset(starting_point).limit(limit).all()
        posts_data = [post.to_dict(user_id) for post in posts]

        return jsonify({'posts_items': posts_data}), 200

    except SQLAlchemyError as e:
        msg = f"Failed to retrieve posts. \nError: {str(e)}"
        logger.log(level=40, msg=msg)
        return jsonify({'status': 'failed', 'message': msg}), 500

    except Exception as e:
        msg = f"Failed to retrieve posts. \nError: {str(e)}"
        logger.log(level=40, msg=msg)
        return jsonify({'error': msg}), 500


@post_service_bp.route('/posts2', methods=['GET'])
@jwt_required()
def get_all_posts():
    try:
        user = get_jwt_identity()
        posts = Post.query.order_by(desc(Post.Date_posted)).all()
        posts_data = [post.to_dict(user) for post in posts]

        return jsonify({"status": "success", "posts": posts_data}), 200

    except SQLAlchemyError as e:
        msg = f"Failed to retrieve posts. \nError: {str(e)}"
        logger.log(level=40, msg=msg)
        return jsonify({'status': 'failed', 'message': msg}), 500

    except Exception as e:
        msg = f"Failed to retrieve posts. \nError: {str(e)}"
        logger.log(level=40, msg=msg)
        return jsonify({'error': msg}), 500


@post_service_bp.route('/posts/<int:post_id>', methods=['GET'])
@jwt_required()
def get_post_by_id(post_id):
    try:
        # user = get_jwt_identity()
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


@post_service_bp.route('/users/<int:user_id>/posts/<int:post_id>', methods=['PATCH'])
@jwt_required()
@post_update_decorator()
@json_validator(post_update_schema)
def update_post(user_id, post_id):
    try:
        current_user = User.query.get(user_id)
        if not current_user:
            msg = f"User with ID {user_id} not found."
            logger.error(msg)
            return jsonify({"status": "failed", "message": msg}), 404

        post = Post.query.get(post_id)
        if not post:
            msg = f"Post with ID {post_id} not found."
            logger.error(msg)
            return jsonify({"status": "failed", "message": msg}), 404

        data = request.get_json()
        if not data:
            msg = "No JSON data provided."
            logger.error(msg)
            return jsonify({"status": "failed", "message": msg}), 400

        content = data.get('Content')
        image_base64 = data.get('Image_base64')

        if content:
            post.Content = content + " (Edited)"
            post.Date_posted = datetime.utcnow()
        if image_base64:
            post.Image_base64 = image_base64

        db.session.commit()

        msg = f"Post with ID {post_id} updated by {current_user.Username}"
        logger.info(msg)
        return jsonify({"status": "success", "message": msg}), 200

    except SQLAlchemyError as e:
        msg = f"Failed to update post with ID {post_id}. SQLAlchemyError: {str(e)}"
        logger.error(msg)
        return jsonify({'status': 'failed', 'message': msg}), 500

    except Exception as e:
        msg = f"Failed to update post with ID {post_id}. Exception: {str(e)}"
        logger.error(msg)
        return jsonify({'error': msg}), 500


@post_service_bp.route('/users/<int:user_id>/posts/<int:post_id>', methods=['DELETE'])
@jwt_required()
@post_delete_decorator()
def delete_post(user_id, post_id):
    try:
        current_user = User.query.get(user_id)
        print("current:", user_id)

        post = Post.query.get(post_id)

        if not post:
            msg = f"Post Id:{post_id} does not exist"
            logger.log(level=20, msg=msg)
            return jsonify({"status": "failed", "message": msg}), 404

        Like.query.filter_by(PostId=post_id).delete()

        Comment.query.filter_by(PostId=post_id).delete()

        db.session.flush()

        db.session.delete(post)
        db.session.commit()

        msg = f"Post ID:{post_id} deleted by {current_user.Username}"
        logger.log(level=20, msg=msg)
        return jsonify({"status": "success", "message": msg}), 204

    except SQLAlchemyError as e:
        db.session.rollback()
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
        current_user = get_jwt_identity()

        user = User.query.filter_by(Id=user_id).first()
        if not user:
            msg = f"User Id:{user_id} does not exist"
            logger.log(level=20, msg=msg)
            return jsonify(None, {"status": "failed", "message": msg}), 404

        posts_data = [post.to_dict(current_user) for post in
                      Post.query.filter_by(UserId=user_id).order_by(desc(Post.Date_posted)).all()]

        return jsonify({"posts": posts_data}), 200

    except SQLAlchemyError as e:
        msg = f"Failed to retrieve posts for user ID: {user_id}. \nError: {str(e)}"
        logger.log(level=40, msg=msg)
        return jsonify({'status': 'failed', 'message': msg}), 500

    except Exception as e:
        msg = f"Failed to retrieve posts for user ID: {user_id}. \nError: {str(e)}"
        logger.log(level=40, msg=msg)
        return jsonify({'error': msg}), 500


