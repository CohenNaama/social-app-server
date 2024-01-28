from flask import Blueprint, request, jsonify, abort
from flask_jwt_extended import jwt_required, get_jwt_identity, get_jwt
from ..models import User, db, Friend
from ..middleware.helpers import is_admin, user_update_schema, user_create_schema, login_schema
from ..middleware.jwt_decorators import user_required, permission_required
from ..logging_config import logger
from sqlalchemy.exc import SQLAlchemyError


friend_service_bp = Blueprint('friend_service', __name__)


@friend_service_bp.route('/users/<int:user_id>/friends', methods=['GET'])
@jwt_required()
@permission_required()
def get_user_friends(user_id):
    try:
        user_friends = Friend.query.filter((Friend.Friend1 == user_id) | (Friend.Friend2 == user_id)).all()

        if not user_friends:
            return jsonify([]), 200

        friends_data = [friend.to_dict() for friend in user_friends]
        return jsonify({"Friends": friends_data}), 200

    except SQLAlchemyError as e:
        msg = f"Failed to fetch friends for user ID: {user_id}. \nError: {str(e)}"
        logger.log(level=40, msg=msg)
        return jsonify({'status': 'failed', 'message': msg}), 500

    except Exception as e:
        msg = f"Failed to fetch friends for user ID: {user_id}. \nError: {str(e)}"
        logger.log(level=40, msg=msg)
        return jsonify({'status': 'failed', 'message': msg}), 500


@friend_service_bp.route('/users/<int:user_id>/friends/cancel_friendship', methods=['POST'])
@jwt_required()
def cancel_friendship(friend_id):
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

        msg = f"Friendship with User Id:{friend_id} canceled."
        logger.log(level=40, msg=msg)
        return jsonify({"status": "success", "message": msg}), 204

    except Exception as e:
        msg = f"Failed to cancel friendship. Error: {str(e)}"
        logger.log(level=40, msg=msg)
        return jsonify({'status': 'failed', 'message': msg}), 500


# @friend_service_bp.route('/users/<int:user_id>/friends/mutual_friends', methods=['GET'])
# @jwt_required()
# def get_user_mutual_friends(user_id):
#     try:
#         current_user_id = get_jwt_identity()
#
#         if current_user_id != user_id and not is_admin(user_id):
#             msg = "Permission denied. You can only view your own information."
#             logger.log(level=40, msg=msg)
#             return jsonify(None, {"status": "failed", "message": msg}), 403
#
#         user = User.query.filter_by(Id=user_id).first()
#         if not user:
#             msg = f"User Id:{user_id} does not exist"
#             logger.log(level=20, msg=msg)
#             return jsonify(None, {"status": "failed", "message": msg}), 404
#
#         mutual_friends = user.Friends and user.Followed_by
#         mutual_friends_data = [friend.to_dict() for friend in mutual_friends]
#
#         return jsonify({"Mutual_friends": mutual_friends_data}), 200
#
#     except SQLAlchemyError as e:
#         msg = f"Failed to retrieve mutual friends for user ID: {user_id}. \nError: {str(e)}"
#         logger.log(level=40, msg=msg)
#         return jsonify({'status': 'failed', 'message': msg}), 500


# def get_user_friend_by_id(friend_id):


