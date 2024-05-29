from datetime import datetime
from flask import Blueprint, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from ..models import User, db, Friend
from ..middleware.jwt_decorators import user_required, permission_required
from ..logging_config import logger
from sqlalchemy.exc import SQLAlchemyError


friend_service_bp = Blueprint('friend_service', __name__)


@friend_service_bp.route('/users/<int:user_id>/friends', methods=['GET'])
@jwt_required()
# @permission_required()
def get_user_friends(user_id):
    try:
        user_friends = Friend.query.filter((Friend.Friend1 == user_id) | (Friend.Friend2 == user_id)).all()

        # if not user_friends:
        #     return jsonify([]), 200

        friends_data = [friend.to_dict(user_id) for friend in user_friends]
        return jsonify({"Friends": friends_data}), 200

    except SQLAlchemyError as e:
        msg = f"Failed to fetch friends for user ID: {user_id}. \nError: {str(e)}"
        logger.log(level=40, msg=msg)
        return jsonify({'status': 'failed', 'message': msg}), 500

    except Exception as e:
        msg = f"Failed to fetch friends for user ID: {user_id}. \nError: {str(e)}"
        logger.log(level=40, msg=msg)
        return jsonify({'status': 'failed', 'message': msg}), 500


@friend_service_bp.route('/users/<int:user_id>/friends/<int:friend_id>', methods=['GET'])
@jwt_required()
@permission_required()
def get_user_friend(user_id, friend_id):
    try:
        friend = Friend.query.filter(
            ((Friend.Friend1 == user_id) & (Friend.Friend2 == friend_id)) |
            ((Friend.Friend1 == friend_id) & (Friend.Friend2 == user_id))
        ).first()

        if not friend:
            msg = f"No friend found with ID: {friend_id}."
            logger.log(level=40, msg=msg)
            return jsonify({"status": "failed", "message": msg}), 404

        friend_data = friend.to_dict()
        return jsonify({"Friend": friend_data}), 200

    except SQLAlchemyError as e:
        msg = f"Failed to fetch friend information for user ID: {user_id} and friend ID: {friend_id}. \nError: {str(e)}"
        logger.log(level=40, msg=msg)
        return jsonify({'status': 'failed', 'message': msg}), 500

    except Exception as e:
        msg = f"Failed to fetch friend information for user ID: {user_id} and friend ID: {friend_id}. \nError: {str(e)}"
        logger.log(level=40, msg=msg)
        return jsonify({'status': 'failed', 'message': msg}), 500


@friend_service_bp.route('/users/<int:user_id>/friends/cancel_friendship/<int:friend_id>', methods=['POST'])
@jwt_required()
@user_required()
def cancel_friendship(user_id, friend_id):
    try:
        current_user_id = get_jwt_identity()

        if current_user_id == friend_id:
            msg = "You cannot cancel friendship with yourself."
            logger.log(level=40, msg=msg)
            return jsonify({"status": "failed", "message": msg}), 400

        friend_user = User.query.get(friend_id)

        if not friend_user:
            msg = f"Friend Id:{friend_id} does not exist"
            logger.log(level=40, msg=msg)
            return jsonify({"status": "failed", "message": msg}), 404

        friendship = Friend.query.filter(
            ((Friend.Friend1 == current_user_id) & (Friend.Friend2 == friend_id)) |
            ((Friend.Friend1 == friend_id) & (Friend.Friend2 == current_user_id))
        ).all()

        if not friendship:
            msg = f"No friendship with User Id:{friend_id}."
            logger.log(level=40, msg=msg)
            return jsonify({"status": "failed", "message": msg}), 400

        for friend in friendship:
            db.session.delete(friend)

        db.session.commit()

        msg = f"Friendship with User Id:{friend_id} canceled!"
        logger.log(level=20, msg=msg)
        return jsonify({"status": "success", "message": msg}), 204

    except Exception as e:
        msg = f"Failed to cancel friendship. Error: {str(e)}"
        logger.log(level=40, msg=msg)
        return jsonify({'status': 'failed', 'message': msg}), 500
