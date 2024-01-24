from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from sqlalchemy.exc import SQLAlchemyError
from datetime import datetime

from ..logging_config import logger
from ..middleware.jwt_decorators import user_has_permission
from ..models import Comment, User, Post, db

comment_service_bp = Blueprint('comment_service', __name__)


@comment_service_bp.route('/comments', methods=['POST'])
@jwt_required()
def create_comment():
    try:
        current_user_id = get_jwt_identity()
        print("Current User ID:", current_user_id)

        data = request.get_json()
        content = data.get('Content')
        post_id = data.get('PostId')

        post = Post.query.get(post_id)
        if not post:
            msg = f"Post with ID {post_id} not found."
            return jsonify({"status": "failed", "message": msg}), 404

        comment = Comment(Content=content, UserId=current_user_id, PostId=post_id)
        db.session.add(comment)
        db.session.commit()

        msg = f"Comment created by user {current_user_id} for post {post_id}"
        return jsonify({"status": "success", "message": msg}), 201

    except SQLAlchemyError as e:
        msg = f"Failed to create a comment. \nError: {str(e)}"
        return jsonify({'status': 'failed', 'message': msg}), 500


@comment_service_bp.route('/comments/<int:comment_id>', methods=['DELETE'])
@jwt_required()
@user_has_permission()
def delete_comment(comment_id):
    try:
        current_user_id = get_jwt_identity()
        print("current:", current_user_id)

        comment = Comment.query.get(comment_id)
        print("comment:", comment)

        # if comment.UserId != current_user_id:
        #     msg = "Permission denied. You can only delete your own posts."
        #     logger.log(level=40, msg=msg)
        #     return jsonify({"status": "failed", "message": msg}), 403

        if not comment:
            msg = f"Comment Id:{comment_id} not found."
            logger.log(level=40, msg=msg)
            return jsonify({"status": "failed", "message": msg}, 404)

        db.session.delete(comment)
        db.session.commit()

        msg = f"Comment ID:{comment_id} deleted successfully."
        logger.log(level=20, msg=msg)
        return jsonify({"status": "success", "message": msg}), 200

    except SQLAlchemyError as e:
        msg = f"Failed to delete comment ID: {comment_id}. \nError: {str(e)}"
        logger.log(level=40, msg=msg)
        return jsonify({'status': 'failed', 'message': msg}), 500
