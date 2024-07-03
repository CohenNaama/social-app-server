from flask import Blueprint, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from sqlalchemy.exc import SQLAlchemyError
from ..logging_config import logger
from ..models import User, Post, db, Like, Notification
from ..app import socketio
from .notification_service import create_notification

like_service_bp = Blueprint('like_service', __name__)


@like_service_bp.route('/posts/<int:post_id>/like-unlike', methods=['POST'])
@jwt_required()
def like_post(post_id):
    try:
        current_user_id = get_jwt_identity()
        post = Post.query.get(post_id)

        if not post:
            return jsonify({'error': 'Post not found.'}), 404

        existing_like = Like.query.filter_by(UserId=current_user_id, PostId=post_id).first()

        if existing_like:
            db.session.delete(existing_like)
            db.session.commit()
            return jsonify({'message': 'Post disliked successfully.', 'liked': False}), 204
        else:
            new_like = Like(UserId=current_user_id, PostId=post_id)
            db.session.add(new_like)

            notification_message = f'{User.query.get(current_user_id).Username} liked your post.'
            notification = create_notification(post.UserId, notification_message)

            socketio.emit('new_notification', notification.to_dict(), to=f'user_{post.UserId}')

            db.session.commit()

            return jsonify({'message': 'Post liked successfully.', 'liked': True}), 204

    except SQLAlchemyError as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

    except Exception as e:
        return jsonify({'error': str(e)}), 500


@like_service_bp.route('/posts/<int:post_id>/likes', methods=['GET'])
@jwt_required()
def get_likes(post_id):
    try:
        post = Post.query.get(post_id)

        if not post:
            msg = 'Post not found.'
            logger.log(level=40, msg=msg)
            return jsonify({'error': msg}), 404

        likes = db.session.query(Like, User.Username).join(User, Like.UserId == User.Id).filter(Like.PostId == post_id)
        user_names = [username for _, username in likes]

        return jsonify({'likes': user_names}), 200

    except Exception as e:
        msg = f'Failed to get likes. Error: {str(e)}'
        logger.log(level=40, msg=msg)
        return jsonify({'error': msg}), 500
