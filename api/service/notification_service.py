from ..models import Notification, db
from flask import Blueprint, request, jsonify
from sqlalchemy.exc import SQLAlchemyError
from flask_jwt_extended import jwt_required, get_jwt_identity


def create_notification(user_id, message):
    try:
        notification = Notification(UserId=user_id, Message=message)
        db.session.add(notification)
        db.session.flush()
        return notification
    except SQLAlchemyError as e:
        db.session.rollback()
        raise e


def get_notifications(user_id):
    notifications = Notification.query.filter_by(UserId=user_id).order_by(Notification.Created_at.desc()).all()
    return [notification.to_dict() for notification in notifications]


def mark_notification_as_read(notification_id):
    notification = Notification.query.get(notification_id)
    if notification:
        notification.Read = True
        db.session.commit()
        return notification.to_dict()
    return None


notifications_service_bp = Blueprint('notifications', __name__)


@notifications_service_bp.route('/notifications', methods=['POST'])
def create_notification_route():
    data = request.json
    user_id = data['user_id']
    message = data['message']
    try:
        notification = create_notification(user_id, message)
        db.session.commit()
        return jsonify(notification), 201
    except SQLAlchemyError as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500


@notifications_service_bp.route('/notifications/<int:user_id>', methods=['GET'])
def get_notifications_route(user_id):
    try:
        notifications = get_notifications(user_id)
        return jsonify(notifications), 200
    except SQLAlchemyError as e:
        return jsonify({'error': str(e)}), 500


@notifications_service_bp.route('/notifications/<int:notification_id>/read', methods=['POST'])
@jwt_required()
def mark_notification_as_read_route(notification_id):
    try:
        current_user_id = get_jwt_identity()
        notification = Notification.query.filter_by(Id=notification_id, UserId=current_user_id).first()

        if notification:
            notification.Read = True
            db.session.commit()
            return jsonify(notification.to_dict()), 200
        return jsonify({'error': 'Notification not found'}), 404
    except SQLAlchemyError as e:
        return jsonify({'error': str(e)}), 500


# New delete_notification_route
@notifications_service_bp.route('/notifications/<int:notification_id>', methods=['DELETE'])
@jwt_required()
def delete_notification_route(notification_id):
    try:
        current_user_id = get_jwt_identity()
        notification = Notification.query.filter_by(Id=notification_id, UserId=current_user_id).first()

        if notification:
            db.session.delete(notification)
            db.session.commit()
            return jsonify({'message': 'Notification deleted successfully'}), 200
        return jsonify({'error': 'Notification not found'}), 404
    except SQLAlchemyError as e:
        return jsonify({'error': str(e)}), 500
