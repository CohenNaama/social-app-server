from flask import Blueprint, request, jsonify, abort
from flask_jwt_extended import jwt_required, get_jwt_identity, get_jwt
from ..middleware.jwt_decorators import admin_required, json_validator
from ..models import User, db, Friend, FriendRequest
from ..middleware.helpers import is_admin, user_update_schema, user_create_schema, login_schema
from ..middleware.jwt_decorators import user_required, permission_required
from ..logging_config import logger

friendRequest_service_bp = Blueprint('friendRequest_service', __name__)


@friendRequest_service_bp.route('/friends/send_request/<int:friend_id>', methods=['POST'])
@jwt_required()
def send_friend_request(friend_id):
    try:
        current_user_id = get_jwt_identity()

        current_user = User.query.get(current_user_id)
        friend_user = User.query.get(friend_id)

        if not current_user or not friend_user:
            msg = "Invalid user ID."
            logger.log(level=40, msg=msg)
            return jsonify({"status": "failed", "message": msg}), 404

        if current_user_id == friend_id:
            msg = "You cannot send a friend request to yourself."
            logger.log(level=40, msg=msg)
            return jsonify({"status": "failed", "message": msg}), 400

        existing_request_from_current_user = FriendRequest.query.filter_by(Sender_id=current_user_id,
                                                                           Receiver_id=friend_id).first()
        existing_request_from_friend = FriendRequest.query.filter_by(Sender_id=friend_id,
                                                                     Receiver_id=current_user_id).first()

        if existing_request_from_current_user:
            msg = "Friend request already sent."
            logger.log(level=40, msg=msg)
            return jsonify({"status": "failed", "message": msg}), 400

        if existing_request_from_friend:
            msg = "Friend request already received from the other user."
            logger.log(level=40, msg=msg)
            return jsonify({"status": "failed", "message": msg}), 400

        if are_friends(current_user_id, friend_id):
            msg = "Users are already friends."
            logger.log(level=40, msg=msg)
            return jsonify({"status": "failed", "message": msg}), 400

        friend_request = FriendRequest(Sender_id=current_user_id, Receiver_id=friend_id)

        db.session.add(friend_request)
        db.session.commit()

        msg = f"Friend request sent to User Id:{friend_id}."
        logger.log(level=20, msg=msg)
        return jsonify({"status": "success", "message": msg}), 200

    except Exception as e:
        msg = f"Failed to send friend request. Error: {str(e)}"
        logger.log(level=20, msg=msg)
        return jsonify({'status': 'failed', 'message': msg}), 500


def are_friends(user_id1, user_id2):
    friendship1 = Friend.query.filter_by(Friend1=user_id1, Friend2=user_id2).first()
    friendship2 = Friend.query.filter_by(Friend1=user_id2, Friend2=user_id1).first()

    return friendship1 is not None or friendship2 is not None


@friendRequest_service_bp.route('/friends/accept_request/<int:requester_id>', methods=['POST'])
@jwt_required()
def accept_friend_request(requester_id):
    try:
        current_user_id = get_jwt_identity()

        if current_user_id == requester_id:
            msg = "You cannot accept a friend request from yourself."
            logger.log(level=40, msg=msg)
            return jsonify({"status": "failed", "message": msg}), 400

        requester_user = User.query.get(requester_id)

        if not requester_user:
            msg = f"Friend Id:{requester_id} does not found."
            logger.log(level=40, msg=msg)
            return jsonify({"status": "failed", "message": msg}), 404

        existing_request = FriendRequest.query.filter_by(Sender_id=requester_id,
                                                         Receiver_id=current_user_id).first()
        if not existing_request:
            msg = f"No friend request from User Id:{requester_id}."
            logger.log(level=40, msg=msg)
            return jsonify({"status": "failed", "message": msg}), 400

        friendship = Friend(Friend1=current_user_id, Friend2=requester_id)
        db.session.add(friendship)

        db.session.delete(existing_request)

        db.session.commit()

        msg = f"Friend request from User Id:{requester_id} accepted."
        logger.log(level=40, msg=msg)
        return jsonify({"status": "success", "message": msg}), 200

    except Exception as e:
        msg = f"Failed to accept friend request. Error: {str(e)}"
        logger.log(level=40, msg=msg)
        return jsonify({'status': 'failed', 'message': msg}), 500


@friendRequest_service_bp.route('/friends/reject_request/<int:requester_id>', methods=['POST'])
@jwt_required()
def reject_friend_request(requester_id):
    try:
        current_user_id = get_jwt_identity()

        if current_user_id == requester_id:
            msg = "You cannot reject a friend request from yourself."
            logger.log(level=40, msg=msg)
            return jsonify({"status": "failed", "message": msg }), 400

        requester_user = User.query.get(requester_id)

        if not requester_user:
            msg = f"Friend Id:{requester_id} is not found."
            logger.log(level=40, msg=msg)
            return jsonify({"status": "failed", "message": msg}), 404

        existing_request = FriendRequest.query.filter_by(Sender_id=requester_id, Receiver_id=current_user_id).first()

        if not existing_request:
            msg = f"No friend request from User Id:{requester_id}."
            logger.log(level=40, msg=msg)
            return jsonify({"status": "failed", "message": msg}), 400

        db.session.delete(existing_request)
        db.session.commit()

        msg = f"Friend request from User Id:{requester_id} rejected."
        logger.log(level=20, msg=msg)
        return jsonify({"status": "success", "message": msg}), 200

    except Exception as e:
        msg = f"Failed to reject friend request. Error: {str(e)}"
        logger.log(level=40, msg=msg)
        return jsonify({'status': 'failed', 'message': msg}), 500
