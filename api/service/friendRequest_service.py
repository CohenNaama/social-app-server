from datetime import datetime
from flask import Blueprint, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from ..models import User, db, Friend, FriendRequest
from ..middleware.jwt_decorators import user_required
from ..logging_config import logger
from sqlalchemy.exc import SQLAlchemyError
from ..app import socketio
from .notification_service import create_notification


friendRequest_service_bp = Blueprint('friendRequest_service', __name__)


@friendRequest_service_bp.route('/users/<int:user_id>/friends/send_request/<int:friend_id>', methods=['POST'])
@jwt_required()
def send_friend_request(user_id, friend_id):
    try:
        current_user = User.query.get(user_id)
        friend_user = User.query.get(friend_id)
        current_time = datetime.utcnow()

        if not current_user or not friend_user:
            msg = "Invalid user ID."
            logger.log(level=40, msg=msg)
            return jsonify({"status": "failed", "message": msg}), 404

        if user_id == friend_id:
            msg = "You cannot send a friend request to yourself."
            logger.log(level=40, msg=msg)
            return jsonify({"status": "failed", "message": msg}), 400

        if FriendRequest.exists_request(user_id, friend_id):
            msg = "Friend request already exists."
            logger.log(level=40, msg=msg)
            return jsonify({"status": "failed", "message": msg}), 400

        if are_friends(user_id, friend_id):
            msg = "Users are already friends."
            logger.log(level=40, msg=msg)
            return jsonify({"status": "failed", "message": msg}), 400

        friend_request = FriendRequest(Sender_id=user_id, Receiver_id=friend_id, Created_at=current_time)

        db.session.add(friend_request)

        notification_message = f'{current_user.Username} sent you a friend request.'
        notification = create_notification(friend_id, notification_message)

        socketio.emit('new_notification', notification.to_dict(), to=f'user_{friend_id}')

        db.session.commit()

        msg = f"Friend request sent to User Id:{friend_id}."
        logger.log(level=20, msg=msg)
        return jsonify({"status": "success", "message": msg}), 204

    except Exception as e:
        msg = f"Failed to send friend request. Error: {str(e)}"
        logger.log(level=20, msg=msg)
        return jsonify({'status': 'failed', 'message': msg}), 500


@friendRequest_service_bp.route('/users/<int:user_id>/friends/cancel_request/<int:friend_id>', methods=['POST'])
@jwt_required()
def cancel_friend_request(user_id, friend_id):
    try:
        current_user = User.query.get(user_id)
        friend_user = User.query.get(friend_id)

        if not current_user or not friend_user:
            msg = "Invalid user ID."
            logger.error(msg)
            return jsonify({"status": "failed", "message": msg}), 404

        if user_id == friend_id:
            msg = "You cannot cancel a friend request to yourself."
            logger.error(msg)
            return jsonify({"status": "failed", "message": msg}), 400

        friend_request = FriendRequest.query.filter(
            (FriendRequest.Sender_id == user_id) & (FriendRequest.Receiver_id == friend_id)
        ).first()

        if not friend_request:
            msg = "Friend request does not exist."
            logger.error(msg)
            return jsonify({"status": "failed", "message": msg}), 400

        db.session.delete(friend_request)
        db.session.commit()

        msg = f"Friend request to User Id:{friend_id} has been canceled."
        logger.info(msg)
        return jsonify({"status": "success", "message": msg}), 204

    except Exception as e:
        msg = f"Failed to cancel friend request. Error: {str(e)}"
        logger.error(msg)
        db.session.rollback()
        return jsonify({'status': 'failed', 'message': msg}), 500


def are_friends(user_id, friend_id):
    friendship = Friend.query.filter(
        ((Friend.Friend1 == user_id) & (Friend.Friend2 == friend_id)) |
        ((Friend.Friend1 == friend_id) & (Friend.Friend2 == user_id))
    ).first()

    return friendship is not None


@friendRequest_service_bp.route('/users/<int:user_id>/friends/accept_request/<int:requester_id>', methods=['POST'])
@jwt_required()
@user_required()
def accept_friend_request(user_id, requester_id):
    try:
        if user_id == requester_id:
            msg = "You cannot accept a friend request from yourself."
            logger.log(level=40, msg=msg)
            return jsonify({"status": "failed", "message": msg}), 400

        requester_user = User.query.get(requester_id)

        if not requester_user:
            msg = f"Friend Id:{requester_id} does not found."
            logger.log(level=40, msg=msg)
            return jsonify({"status": "failed", "message": msg}), 404

        existing_request = FriendRequest.query.filter_by(Sender_id=requester_id,
                                                         Receiver_id=user_id).first()
        if not existing_request:
            msg = f"No friend request from User Id:{requester_id}."
            logger.log(level=40, msg=msg)
            return jsonify({"status": "failed", "message": msg}), 400

        friendship = Friend(Friend1=user_id, Friend2=requester_id)

        db.session.add(friendship)
        db.session.delete(existing_request)

        notification_message = f'{User.query.get(user_id).Username} accepted your friend request.'
        notification = create_notification(requester_id, notification_message)

        socketio.emit('new_notification', notification.to_dict(), to=f'user_{requester_id}')

        db.session.commit()

        msg = f"Friend request from User Id:{requester_id} accepted."
        logger.log(level=20, msg=msg)
        return jsonify({"status": "success", "message": msg}), 201

    except Exception as e:
        msg = f"Failed to accept friend request. Error: {str(e)}"
        logger.log(level=40, msg=msg)
        return jsonify({'status': 'failed', 'message': msg}), 500


@friendRequest_service_bp.route('/users/<int:user_id>/friends/reject_request/<int:requester_id>', methods=['POST'])
@jwt_required()
@user_required()
def reject_friend_request(user_id, requester_id):
    try:
        if user_id == requester_id:
            msg = "You cannot reject a friend request from yourself!"
            logger.log(level=40, msg=msg)
            return jsonify({"status": "failed", "message": msg}), 400

        requester_user = User.query.get(requester_id)

        if not requester_user:
            msg = f"Friend Id:{requester_id} is not found."
            logger.log(level=40, msg=msg)
            return jsonify({"status": "failed", "message": msg}), 404

        existing_request = FriendRequest.query.filter_by(Sender_id=requester_id, Receiver_id=user_id).first()

        if not existing_request:
            msg = f"No friend request from User Id:{requester_id}."
            logger.log(level=40, msg=msg)
            return jsonify({"status": "failed", "message": msg}), 400

        db.session.delete(existing_request)
        db.session.commit()

        msg = f"Friend request from User Id:{requester_id} rejected."
        logger.log(level=20, msg=msg)
        return jsonify({"status": "success", "message": msg}), 204

    except Exception as e:
        msg = f"Failed to reject friend request. Error: {str(e)}"
        logger.log(level=40, msg=msg)
        return jsonify({'status': 'failed', 'message': msg}), 500


@friendRequest_service_bp.route('/users/<int:user_id>/friend_requests', methods=['GET'])
@jwt_required()
@user_required()
def get_friend_requests(user_id):
    try:
        jwt_user_id = get_jwt_identity()

        user_friend_requests = FriendRequest.query.filter_by(Receiver_id=user_id).all()

        if not user_friend_requests:
            return jsonify([]),  200

        friend_requests_data = [friend_request.to_dict(jwt_user_id) for friend_request in user_friend_requests]
        return jsonify({"FriendRequests": friend_requests_data}), 200

    except SQLAlchemyError as e:
        msg = f"Failed to fetch friend requests for user ID: {user_id}. \nError: {str(e)}"
        logger.log(level=40, msg=msg)
        return jsonify({'status': 'failed', 'message': msg}), 500

    except Exception as e:
        msg = f"Failed to fetch friend requests for user ID: {user_id}. \nError: {str(e)}"
        logger.log(level=40, msg=msg)
        return jsonify({'status': 'failed', 'message': msg}), 500


@friendRequest_service_bp.route('/users/<int:user_id>/friend_requests/sent', methods=['GET'])
@jwt_required()
@user_required()
def get_sent_friend_requests(user_id):
    try:
        jwt_user_id = get_jwt_identity()
        user_sent_requests = FriendRequest.query.filter_by(Sender_id=user_id).all()

        if not user_sent_requests:
            return jsonify([]), 200

        friend_requests_data = [friend_request.to_dict(jwt_user_id) for friend_request in user_sent_requests]
        return jsonify({"SentFriendRequests": friend_requests_data}), 200

    except SQLAlchemyError as e:
        msg = f"Failed to fetch sent friend requests for user ID: {user_id}. \nError: {str(e)}"
        logger.log(level=40, msg=msg)
        return jsonify({'status': 'failed', 'message': msg}), 500

    except Exception as e:
        msg = f"Failed to fetch sent friend requests for user ID: {user_id}. \nError: {str(e)}"
        logger.log(level=40, msg=msg)
        return jsonify({'status': 'failed', 'message': msg}), 500

