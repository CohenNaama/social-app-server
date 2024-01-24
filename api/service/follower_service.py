import logging
from flask import Blueprint, request, jsonify, abort
from flask_jwt_extended import jwt_required, get_jwt_identity, get_jwt
from ..middleware.jwt_decorators import admin_required, json_validator
from ..models import User, db, Role, Claim, Friend, Follower
from .claim_service import create_claims_for_user
from ..middleware.helpers import is_admin, user_update_schema, user_create_schema, login_schema
from ..logging_config import logger
from sqlalchemy.exc import SQLAlchemyError

follower_service_bp = Blueprint('follower_service', __name__)


@follower_service_bp.route('/users/<int:user_id>/followers', methods=['GET'])
@jwt_required()
def get_user_followers(user_id):
    try:
        current_user_id = get_jwt_identity()

        if current_user_id != user_id and not is_admin(user_id):
            msg = "Permission denied. You can only view your own information."
            logger.log(level=40, msg=msg)
            return jsonify(None, {"status": "failed", "message": msg}), 403

        user = User.query.filter_by(Id=user_id).first()

        if not user:
            msg = f"User Id:{user_id} does not exist"
            logger.log(level=20, msg=msg)
            return jsonify(None, {"status": "failed", "message": msg}), 404

        followers = user.Followers
        followers_data = [follower.to_dict() for follower in followers]

        return jsonify({"Followers": followers_data}), 200

    except SQLAlchemyError as e:
        msg = f"Failed to retrieve followers for user ID: {user_id}. \nError: {str(e)}"
        logger.log(level=40, msg=msg)
        return jsonify({'status': 'failed', 'message': msg}), 500


@follower_service_bp.route('/users/follow/<int:followed_id>', methods=['POST'])
@jwt_required()
def follow_user(followed_id):
    try:
        current_user_id = get_jwt_identity()

        if current_user_id == followed_id:
            msg = 'You cannot follow yourself.'
            logger.log(level=40, msg=msg)
            return jsonify({"status": "failed", "message": msg}), 400

        current_user = User.query.get(current_user_id)
        followed_user = User.query.get(followed_id)

        if not followed_user:
            msg = f"User Id:{followed_id} does not exist"
            logger.log(level=20, msg=msg)
            return jsonify({"status": "failed", "message": msg}), 404

        if followed_user in current_user.Followed_by:
            msg = f"You are already following User Id:{followed_id}"
            logger.log(level=20, msg=msg)
            return jsonify({"status": "failed", "message": msg}), 400

        current_user.Followed_by.append(followed_user)
        db.session.commit()

        msg = f"You are now following User Id:{followed_id}"
        logger.log(level=20, msg=msg)
        return jsonify({"status": "success", "message": msg}), 200

    except SQLAlchemyError as e:
        msg = f"Failed to follow user ID: {followed_id}. \nError: {str(e)}"
        logger.log(level=40, msg=msg)
        return jsonify({'status': 'failed', 'message': msg}), 500


@follower_service_bp.route('/users/unfollow/<int:unfollowed_id>', methods=['POST'])
@jwt_required()
def unfollow_user(unfollowed_id):
    try:
        current_user_id = get_jwt_identity()

        current_user = User.query.get(current_user_id)
        unfollowed_user = User.query.get(unfollowed_id)

        if not unfollowed_user:
            msg = f"User Id:{unfollowed_id} does not exist"
            logger.log(level=20, msg=msg)
            return jsonify({"status": "failed", "message": msg}), 404

        if unfollowed_user not in current_user.Followed_by:
            msg = f"You are not following User Id:{unfollowed_id}"
            logger.log(level=20, msg=msg)
            return jsonify({"status": "failed", "message": msg}), 400

        current_user.Followed_by.remove(unfollowed_user)
        db.session.commit()

        msg = f"You have unfollowed User Id:{unfollowed_id}"
        logger.log(level=20, msg=msg)
        return jsonify({"status": "success", "message": msg}), 200

    except SQLAlchemyError as e:
        msg = f"Failed to unfollow user ID: {unfollowed_id}. \nError: {str(e)}"
        logger.log(level=40, msg=msg)
        return jsonify({'status': 'failed', 'message': msg}), 500



