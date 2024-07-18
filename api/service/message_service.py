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
        sender_id = get_jwt_identity()
        recipient_id = data['recipient_id']
        content = data['content']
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

        db.session.commit()

        return jsonify(message.to_dict()), 201
    except SQLAlchemyError as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500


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
        message = Message.query.get(message_id)
        if message:
            db.session.delete(message)
            db.session.commit()
            return jsonify({'message': 'Message deleted successfully'}), 200
        return jsonify({'error': 'Message not found'}), 404
    except SQLAlchemyError as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500
