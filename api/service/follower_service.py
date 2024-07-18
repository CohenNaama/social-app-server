from datetime import datetime
from flask import Blueprint, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from ..models import User, db, Follower
from ..logging_config import logger
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.exc import IntegrityError
from ..app import socketio
from .notification_service import create_notification


follower_service_bp = Blueprint('follower_service', __name__)


@follower_service_bp.route('/users/<int:user_id>/followers', methods=['GET'])
@jwt_required()
def get_user_followers(user_id):
    try:
        current_user_id = get_jwt_identity()

        user = User.query.filter_by(Id=user_id).first()
        if not user:
            msg = f"User Id:{user_id} does not exist"
            logger.log(level=20, msg=msg)
            return jsonify({"status": "failed", "message": msg}), 404

        followers = Follower.query.filter_by(Followed_id=user_id).all()

        followers_data = [follower.to_dict(current_user_id) for follower in followers]
        return jsonify({"Followers": followers_data}), 200

    except SQLAlchemyError as e:
        msg = f"Failed to retrieve followers for user ID: {user_id}. \nError: {str(e)}"
        logger.log(level=40, msg=msg)
        return jsonify({'status': 'failed', 'message': msg}), 500


@follower_service_bp.route('/users/<int:follower_id>/following/<int:followed_id>', methods=['GET'])
@jwt_required()
def is_following(follower_id, followed_id):
    try:
        is_following = Follower.is_following(follower_id, followed_id)
        return jsonify({'is_following': is_following}), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@follower_service_bp.route('/users/follow/<int:followed_id>', methods=['POST'])
@jwt_required()
def follow_user(followed_id):
    try:
        current_user_id = get_jwt_identity()

        if current_user_id == followed_id:
            msg = 'You cannot follow yourself.'
            logger.log(level=40, msg=msg)
            return jsonify({"status": "failed", "message": msg}), 400

        followed_user = User.query.get(followed_id)

        if not followed_user:
            msg = f"User Id:{followed_id} does not exist"
            logger.log(level=20, msg=msg)
            return jsonify({"status": "failed", "message": msg}), 404

        is_followed = Follower.query.filter_by(Follower_id=current_user_id, Followed_id=followed_id).first()

        if is_followed:
            msg = f"You are already following User Id:{followed_id}"
            logger.log(level=20, msg=msg)
            return jsonify({"status": "failed", "message": msg}), 400

        current_time = datetime.utcnow()

        new_follow = Follower(Follower_id=current_user_id, Followed_id=followed_id, Created_at=current_time)
        db.session.add(new_follow)

        notification_message = f'{User.query.get(current_user_id).Username} started following you.'
        notification = create_notification(followed_id, notification_message)

        socketio.emit('new_notification', notification.to_dict(), to=f'user_{followed_id}')

        db.session.commit()

        msg = f"You are following User Id:{followed_id}"
        logger.log(level=20, msg=msg)
        return jsonify({"status": "success", "message": msg}), 204

    except IntegrityError as e:
        db.session.rollback()
        msg = f"Failed to follow user ID: {followed_id}. \nError: {str(e)}"
        logger.log(level=40, msg=msg)
        return jsonify({'status': 'failed', 'message': msg}), 500

    except SQLAlchemyError as e:
        msg = f"Failed to follow user ID: {followed_id}. \nError: {str(e)}"
        logger.log(level=40, msg=msg)
        return jsonify({'status': 'failed', 'message': msg}), 500


@follower_service_bp.route('/users/unfollow/<int:followed_id>', methods=['POST'])
@jwt_required()
def unfollow_user(followed_id):
    try:
        current_user_id = get_jwt_identity()

        if current_user_id == followed_id:
            msg = 'You cannot unfollow yourself.'
            logger.log(level=40, msg=msg)
            return jsonify({"status": "failed", "message": msg}), 400

        unfollowed_user = User.query.get(followed_id)

        if not unfollowed_user:
            msg = f"User Id:{followed_id} not found"
            logger.log(level=20, msg=msg)
            return jsonify({"status": "failed", "message": msg}), 404

        is_followed = Follower.query.filter_by(Follower_id=current_user_id, Followed_id=followed_id).first()

        if not is_followed:
            msg = f"You are not following User Id:{followed_id}"
            logger.log(level=20, msg=msg)
            return jsonify({"status": "failed", "message": msg}), 400

        db.session.delete(is_followed)

        notification_message = f'{User.query.get(current_user_id).Username} unfollowed you.'
        notification = create_notification(followed_id, notification_message)

        socketio.emit('new_notification', notification.to_dict(), to=f'user_{followed_id}')

        db.session.commit()

        msg = f"You have unfollowed User Id:{followed_id}"
        logger.log(level=20, msg=msg)
        return jsonify({"status": "success", "message": msg}), 204

    except SQLAlchemyError as e:
        db.session.rollback()
        msg = f"Failed to unfollow user ID: {followed_id}. \nError: {str(e)}"
        logger.log(level=40, msg=msg)
        return jsonify({'status': 'failed', 'message': msg}), 500



