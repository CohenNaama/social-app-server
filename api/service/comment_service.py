from datetime import datetime

from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from sqlalchemy.exc import SQLAlchemyError
from ..logging_config import logger
from ..middleware.jwt_decorators import json_validator, comment_delete_decorator, comment_update_decorator
from ..middleware.helpers import comment_schema
from ..models import Comment, Post, db, User, Notification
from .notification_service import create_notification
from sqlalchemy import desc
from ..app import socketio

comment_service_bp = Blueprint('comment_service', __name__)


@comment_service_bp.route('/posts/<int:post_id>/comments', methods=['POST'])
@jwt_required()
@json_validator(comment_schema)
def create_comment(post_id):
    try:
        current_user_id = get_jwt_identity()
        data = request.get_json()
        content = data.get('Content')
        current_time = datetime.utcnow()

        post = Post.query.get(post_id)
        if not post:
            return jsonify({"status": "failed", "message": f"Post with ID {post_id} not found."}), 404

        comment = Comment(Content=content, UserId=current_user_id, PostId=post_id, Date_commented=current_time)
        db.session.add(comment)

        notification_message = f'{User.query.get(current_user_id).Username} commented on your post.'
        notification = create_notification(post.UserId, notification_message)

        db.session.commit()

        socketio.emit('new_notification', notification.to_dict(), to=f'user_{post.UserId}')

        return jsonify({"status": "success", "message": "Comment created successfully."}), 201

    except SQLAlchemyError as e:
        db.session.rollback()
        return jsonify({'status': 'failed', 'message': str(e)}), 500

    except Exception as e:
        return jsonify({'status': 'failed', 'message': str(e)}), 500


@comment_service_bp.route('/posts/<int:post_id>/comments', methods=['GET'])
@jwt_required()
def get_comments(post_id):
    try:
        post = Post.query.get(post_id)

        if not post:
            msg = 'Post not found.'
            logger.log(level=40, msg=msg)
            logger.error(msg)
            return jsonify({'error': msg}), 404

        comments = (
            db.session.query(Comment)
            .filter_by(PostId=post_id)
            .join(User, Comment.UserId == User.Id)
            .order_by(desc(Comment.Date_commented))
            .add_entity(User).all()
        )

        comments_data = [
            {
                'Id': comment.Comment.Id,
                'Content': comment.Comment.Content,
                'Date_commented': comment.Comment.Date_commented,
                'UserId': comment.Comment.UserId,
                'Username': comment.User.Username,

            }
            for comment in comments
        ]

        return jsonify({'comments': comments_data}), 200

    except Exception as e:
        msg = f'Failed to get comments. Error: {str(e)}'
        logger.log(level=40, msg=msg)
        return jsonify({'error': msg}), 500


@comment_service_bp.route('/posts/<int:post_id>/comments/<int:comment_id>', methods=['PATCH'])
@jwt_required()
@comment_update_decorator()
@json_validator(comment_schema)
def update_comment(comment_id, post_id):
    try:
        comment = Comment.query.get(comment_id)

        if not comment:
            msg = f"Comment ID: {comment_id} not found."
            logger.log(level=40, msg=msg)
            return jsonify({"status": "failed", "message": msg}), 404

        data = request.get_json()
        new_content = data.get('Content')

        if new_content is not None:
            comment.Content = new_content

        comment.Date_commented = datetime.utcnow()

        db.session.commit()

        msg = f"Comment ID: {comment_id} updated successfully."
        logger.log(level=20, msg=msg)
        return jsonify({"status": "success", "message": msg}), 204

    except SQLAlchemyError as e:
        msg = f"Failed to update comment ID: {comment_id}. \nError: {str(e)}"
        logger.log(level=40, msg=msg)
        return jsonify({'status': 'failed', 'message': msg}), 500

    except Exception as e:
        msg = f"Failed to update comment ID: {comment_id}. \nError: {str(e)}"
        logger.log(level=40, msg=msg)
        return jsonify({'error': msg}), 500


@comment_service_bp.route('/posts/<int:post_id>/comments/<int:comment_id>', methods=['DELETE'])
@jwt_required()
@comment_delete_decorator()
def delete_comment(comment_id, post_id):
    try:
        current_user_id = get_jwt_identity()
        print("current:", current_user_id)

        comment = Comment.query.get(comment_id)
        print("comment:", comment)

        if not comment:
            msg = f"Comment Id:{comment_id} not found."
            logger.log(level=40, msg=msg)
            return jsonify({"status": "failed", "message": msg}, 404)

        db.session.delete(comment)
        db.session.commit()

        msg = f"Comment ID:{comment_id} deleted successfully!"
        logger.log(level=20, msg=msg)
        return jsonify({"status": "success", "message": msg}), 204

    except SQLAlchemyError as e:
        msg = f"Failed to delete comment ID: {comment_id}. \nError: {str(e)}"
        logger.log(level=40, msg=msg)
        return jsonify({'status': 'failed', 'message': msg}), 500

    except Exception as e:
        msg = f"Failed to delete comment ID: {comment_id}. \nError: {str(e)}"
        logger.log(level=40, msg=msg)
        return jsonify({'error': msg}), 500
