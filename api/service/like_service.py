from flask import Blueprint, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from ..logging_config import logger
from ..middleware.jwt_decorators import user_has_permission
from ..models import User, Post, db, Like

like_service_bp = Blueprint('like_service', __name__)


@like_service_bp.route('/posts/<int:post_id>/like', methods=['POST'])
@jwt_required()
def like_post(post_id):
    try:
        current_user_id = get_jwt_identity()

        post = Post.query.get(post_id)

        if not post:
            msg = 'Post not found.'
            logger.log(level=40, msg=msg)
            return jsonify({'error': msg}), 404

        existing_like = Like.query.filter_by(UserId=current_user_id, PostId=post_id).first()
        if existing_like:
            msg = 'You have already liked this post.'
            logger.log(level=40, msg=msg)
            return jsonify({'error': msg}), 400

        new_like = Like(UserId=current_user_id, PostId=post_id)

        db.session.add(new_like)
        db.session.commit()

        msg = f'Post liked successfully by user ID: {current_user_id}.'
        logger.log(level=20, msg=msg)
        return jsonify({'message': msg}), 200

    except Exception as e:
        msg = f'Failed to like post. Error: {str(e)}'
        logger.log(level=40, msg=msg)
        return jsonify({'error': msg}), 500


@like_service_bp.route('/posts/<int:post_id>/unlike', methods=['POST'])
@jwt_required()
def unlike_post(post_id):
    try:
        current_user_id = get_jwt_identity()

        post = Post.query.get(post_id)

        if not post:
            msg = 'Post not found.'
            logger.log(level=40, msg=msg)
            return jsonify({'error': msg}), 404

        existing_like = Like.query.filter_by(UserId=current_user_id, PostId=post_id).first()
        if not existing_like:
            msg = 'You have already unliked this post.'
            logger.log(level=40, msg=msg)
            return jsonify({'error': msg}), 400

        db.session.delete(existing_like)
        db.session.commit()

        msg = f'Like removed successfully by user ID: {current_user_id}.'
        logger.log(level=20, msg=msg)
        return jsonify({'message': msg}), 200

    except Exception as e:
        msg = f'Failed to unlike post. Error: {str(e)}'
        logger.log(level=40, msg=msg)
        return jsonify({'error': msg}), 500


@like_service_bp.route('/posts/<int:post_id>/likes', methods=['GET'])
@jwt_required()
def get_likes(post_id):
    try:
        post = Post.query.get(post_id)

        if not post:
            msg = 'Post not found.'
            logger.log(level=40, msg=msg)
            return jsonify({'error': msg}), 404

        likes = Like.query.filter_by(PostId=post_id).all()

        user_names = [User.query.get(like.UserId).Username for like in likes]

        return jsonify({'likes': user_names}), 200

    except Exception as e:
        msg = f'Failed to get likes. Error: {str(e)}'
        logger.log(level=40, msg=msg)
        return jsonify({'error': msg}), 500
