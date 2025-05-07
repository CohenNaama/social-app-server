from datetime import datetime
from flask import Blueprint, request, jsonify
from sqlalchemy.exc import SQLAlchemyError
from flask_jwt_extended import jwt_required, get_jwt_identity
from ..models import Message, db, User
from .notification_service import create_notification
from ..app import socketio


message_service_bp = Blueprint('messages', __name__)


@message_service_bp.route('/messages', methods=['POST'])
@jwt_required()
def create_message():
    try:
        data = request.get_json()
        print("Request data:", data)
        sender_id = get_jwt_identity()
        print("Sender ID:", sender_id)
        recipient_id = data['recipient_id']
        content = data['content']

        if not recipient_id or not content:
            return jsonify({'error': 'Recipient ID and content are required.'}), 400

        created_at = datetime.utcnow()
        read = False

        message = Message(
            Sender_id=sender_id,
            Recipient_id=recipient_id,
            Content=content,
            Created_at=created_at,
            Read=read
        )
        db.session.add(message)

        notification_message = f'{User.query.get(sender_id).Username} sent you a chat message.'
        notification = create_notification(recipient_id, notification_message)

        socketio.emit('new_notification', notification.to_dict(), to=f'user_{recipient_id}')
        socketio.emit('receive_message', message.to_dict(), room=f'user_{recipient_id}')

        unread_count_by_sender = db.session.query(
            Message.Sender_id, db.func.count(Message.Id).label('unread_count')
        ).filter(
            Message.Recipient_id == recipient_id,
            Message.Read == False
        ).group_by(Message.Sender_id).all()

        unread_count_by_sender_dict = {str(sender): count for sender, count in unread_count_by_sender}
        print("unread_count_by_sender_dict:", unread_count_by_sender_dict)  # Debugging line
        socketio.emit('unread_messages_by_sender', unread_count_by_sender_dict, room=f'user_{recipient_id}')

        unread_count = Message.query.filter_by(Recipient_id=recipient_id, Read=False).count()
        socketio.emit('unread_message_count', {'unread_count': unread_count}, room=f'user_{recipient_id}')

        db.session.commit()

        return jsonify(message.to_dict()), 201
    # except SQLAlchemyError as e:
    #     db.session.rollback()
    #     return jsonify({'error': str(e)}), 500

    except SQLAlchemyError as e:

        db.session.rollback()

        print(f"SQLAlchemyError: {str(e)}")  # Log the error for debugging

        return jsonify({'error': str(e)}), 500

    except Exception as e:

        print(f"Exception: {str(e)}")  # Log any other exceptions for debugging

        return jsonify({'error': str(e)}), 500


# @message_service_bp.route('/messages', methods=['POST'])
# @jwt_required()
# def create_message():
#     try:
#         data = request.get_json()
#         sender_id = get_jwt_identity()
#         recipient_id = data['recipient_id']
#         content = data['content']
#         created_at = datetime.utcnow()
#         read = False
#
#         message = Message(
#             Sender_id=sender_id,
#             Recipient_id=recipient_id,
#             Content=content,
#             Created_at=created_at,
#             Read=read
#         )
#         db.session.add(message)
#
#
#         notification_message = f'{User.query.get(sender_id).Username} sent you a chat message.'
#         notification = create_notification(recipient_id, notification_message)
#
#         socketio.emit('new_notification', notification.to_dict(), to=f'user_{recipient_id}')
#         socketio.emit('receive_message', message.to_dict(), room=f'user_{recipient_id}')
#
#         unread_count_by_sender = db.session.query(
#             Message.Sender_id, db.func.count(Message.Id).label('unread_count')
#         ).filter(
#             Message.Recipient_id == recipient_id,
#             Message.Read.is_(False)
#         ).group_by(Message.Sender_id).all()
#
#         unread_count_by_sender_dict = {str(sender): count for sender, count in unread_count_by_sender}
#         socketio.emit('unread_messages_by_sender', unread_count_by_sender_dict, room=f'user_{recipient_id}')
#
#         unread_count = Message.query.filter_by(Recipient_id=recipient_id, Read=False).count()
#         socketio.emit('unread_message_count', {'unread_count': unread_count}, room=f'user_{recipient_id}')
#
#         db.session.commit()
#
#         # notification_message = f'{User.query.get(sender_id).Username} sent you a chat message.'
#         # notification = create_notification(recipient_id, notification_message)
#         #
#         # socketio.emit('new_notification', notification.to_dict(), to=f'user_{recipient_id}')
#         # socketio.emit('receive_message', message.to_dict(), room=f'user_{recipient_id}')
#         # # db.session.commit()
#         #
#         # unread_count_by_sender = db.session.query(
#         #     Message.Sender_id, db.func.count(Message.Id).label('unread_count')
#         # ).filter(
#         #     str(Message.Recipient_id) == str(recipient_id),
#         #     Message.Read is False
#         # ).group_by(Message.Sender_id).all()
#         #
#         # unread_count_by_sender_dict = {str(sender): count for sender, count in unread_count_by_sender}
#         # socketio.emit('unread_messages_by_sender', unread_count_by_sender_dict, room=f'user_{recipient_id}')
#         #
#         # unread_count = Message.query.filter_by(Recipient_id=recipient_id, Read=False).count()
#         # socketio.emit('unread_message_count', {'unread_count': unread_count}, room=f'user_{recipient_id}')
#         #
#         # db.session.commit()
#
#
#         return jsonify(message.to_dict()), 201
#     except SQLAlchemyError as e:
#         db.session.rollback()
#         return jsonify({'error': str(e)}), 500


@message_service_bp.route('/messages/received', methods=['GET'])
@jwt_required()
def get_received_messages():
    try:
        user_id = get_jwt_identity()
        friend_id = request.args.get('friend_id')
        if not friend_id:
            return jsonify({'error': 'Friend ID is required'}), 400

        messages = Message.query.filter_by(Recipient_id=user_id,
                                           Sender_id=friend_id).order_by(Message.Created_at.desc()).all()
        return jsonify([message.to_dict() for message in messages]), 200
    except SQLAlchemyError as e:
        return jsonify({'error': str(e)}), 500


@message_service_bp.route('/messages/sent', methods=['GET'])
@jwt_required()
def get_sent_messages():
    try:
        user_id = get_jwt_identity()
        friend_id = request.args.get('friend_id')
        if not friend_id:
            return jsonify({'error': 'Friend ID is required'}), 400

        messages = Message.query.filter_by(Sender_id=user_id,
                                           Recipient_id=friend_id).order_by(Message.Created_at.desc()).all()
        return jsonify([message.to_dict() for message in messages]), 200
    except SQLAlchemyError as e:
        return jsonify({'error': str(e)}), 500


@message_service_bp.route('/messages/<int:message_id>', methods=['GET'])
@jwt_required()
def get_message(message_id):
    try:
        message = Message.query.get(message_id)
        if message:
            return jsonify(message.to_dict()), 200
        return jsonify({'error': 'Message not found'}), 404
    except SQLAlchemyError as e:
        return jsonify({'error': str(e)}), 500


@message_service_bp.route('/messages/<int:message_id>', methods=['DELETE'])
@jwt_required()
def delete_message(message_id):
    try:
        user_id = get_jwt_identity()

        message = Message.query.get(message_id)
        if message:
            if str(message.Sender_id) != str(user_id):
                return jsonify({'error': 'Permission denied. You can only delete your own messages.'}), 403
            db.session.delete(message)
            db.session.commit()
            return jsonify({'message': 'Message deleted successfully', 'message_id': message_id}), 204
        return jsonify({'error': 'Message not found'}), 404
    except SQLAlchemyError as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500


@message_service_bp.route('/messages/mark_as_read', methods=['POST'])
@jwt_required()
def mark_messages_as_read():
    try:
        user_id = get_jwt_identity()
        data = request.get_json()
        message_ids = data.get('message_ids', [])
        # print("message_ids:", message_ids)

        if not message_ids:
            return jsonify({'error': 'No message IDs provided'}), 400

        print(f"Received message_ids: {message_ids}")

        # Check if message_ids is an array
        if not isinstance(message_ids, list):
            return jsonify({'error': 'message_ids must be a list'}), 400

        messages = Message.query.filter(Message.Id.in_(message_ids), Message.Recipient_id == user_id).all()
        print("messages:", messages)

        for message in messages:
            message.Read = True

        db.session.commit()

        unread_count = Message.query.filter_by(Recipient_id=user_id, Read=False).count()
        socketio.emit('unread_message_count', {'unread_count': unread_count}, room=f'user_{user_id}')

        return jsonify({'message': 'Messages marked as read successfully'}), 201
    except SQLAlchemyError as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500


@message_service_bp.route('/messages/unread_count', methods=['GET'])
@jwt_required()
def get_unread_messages_count():
    try:
        user_id = get_jwt_identity()
        unread_count = Message.query.filter_by(Recipient_id=user_id, Read=False).count()
        return jsonify({'unread_count': unread_count}), 200
    except SQLAlchemyError as e:
        return jsonify({'error': str(e)}), 500


@message_service_bp.route('/messages/recent', methods=['GET'])
@jwt_required()
def get_recent_messages():
    try:
        user_id = get_jwt_identity()
        messages = Message.query.filter(
            (Message.Recipient_id == user_id) | (Message.Sender_id == user_id)
        ).order_by(Message.Created_at.desc()).limit(10).all()
        return jsonify([message.to_dict() for message in messages]), 200
    except SQLAlchemyError as e:
        return jsonify({'error': str(e)}), 500


@message_service_bp.route('/messages/unread', methods=['GET'])
@jwt_required()
def get_unread_messages():
    try:
        user_id = get_jwt_identity()
        messages = Message.query.filter_by(Recipient_id=user_id, Read=False).order_by(Message.Created_at.desc()).all()
        return jsonify([message.to_dict() for message in messages]), 200
    except SQLAlchemyError as e:
        return jsonify({'error': str(e)}), 500


@message_service_bp.route('/messages/unread_by_sender', methods=['GET'])
@jwt_required()
def get_unread_messages_by_sender():
    try:
        user_id = get_jwt_identity()
        unread_messages = db.session.query(
            Message.Sender_id, db.func.count(Message.Id).label('unread_count')
        ).filter_by(Recipient_id=user_id, Read=False).group_by(Message.Sender_id).all()

        unread_messages_dict = {str(message.Sender_id): message.unread_count for message in unread_messages}

        return jsonify(unread_messages_dict), 200
    except SQLAlchemyError as e:
        return jsonify({'error': str(e)}), 500
