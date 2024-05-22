from datetime import datetime, timedelta
from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity, create_access_token
# from ..app import socketio
from ..middleware.jwt_decorators import json_validator, permission_required, user_required
from ..models import User, db, Role, Claim, Post, Friend, FriendRequest, Follower, Profile, Like, Comment
from .claim_service import create_claims_for_user
from ..middleware.helpers import user_create_schema, user_update_schema, login_schema
from ..logging_config import logger
from sqlalchemy.exc import IntegrityError, SQLAlchemyError


user_service_bp = Blueprint('user_service', __name__)


# @socketio.on('/login', namespace='/alerts')
@user_service_bp.route("/login", methods=["POST"])
@json_validator(schema=login_schema)
def login():
    # print('Client connected to /alerts')
    try:
        data = request.json
        user = User.query.filter_by(Username=data.get("Username")).first()

        if user is None:
            logger.log(level=20, msg="Username or/and password invalid")
            return jsonify({"Message": "Username or/and password invalid"}), 401

        password_checked = user.check_password(data.get("Password"))

        if password_checked is False:
            logger.log(level=20, msg="Username or/and password invalid")
            return jsonify({"Message": "Username or/and password invalid"}), 401

        user_claims = Claim.query.filter_by(UserId=user.Id).all()

        iat = datetime.utcnow()
        exp = datetime.utcnow() + timedelta(hours=24)

        additional_claims = {
            'iat': iat,
            "exp": exp,
            }

        all_claims = {claim.Type: claim.Value for claim in user_claims}
        all_claims.update(additional_claims)

        access_token = create_access_token(identity=user.Id, additional_claims=all_claims)
        # socketio.emit('UserConnected', {'sid': user.Id}, namespace='/alerts')
        return jsonify(access_token=access_token, type='Bearer', iat=iat, exp=exp), 200

    except SQLAlchemyError as e:
        msg = f"Database error during login: {str(e)}"
        logger.log(level=40, msg=msg)
        return jsonify({"Error": msg}), 500

    except Exception as e:
        msg = f"An unexpected error occurred during login: {str(e)}"
        logger.log(level=40, msg=msg)
        return jsonify({"Error": msg}), 500


@user_service_bp.route('/users', methods=['POST'])
@json_validator(schema=user_create_schema)
def create_user():
    try:
        body = request.get_json()
        username = body.get('Username', None)
        email = body.get('Email', None)
        password = body.get('Password', None)

        user = User.query.filter((User.Email == email) | (User.Username == username)).first()
        if not user:
            user_role = Role.query.filter(Role.Name == 'Customer').first()

            if not user_role:
                msg = 'User role not found.'
                logger.log(level=40, msg=msg)
                return jsonify({
                    'status': 'fail',
                    'message': msg,
                }), 500

            try:
                new_user = User(
                    Username=username,
                    Email=email,
                    Role_id=user_role.Id,
                )
                new_user.set_password(password)
                db.session.add(new_user)
                db.session.flush()
                print(new_user.Id)
                create_claims_for_user(user_id=new_user.Id,
                                           username=username,
                                           email=email,
                                           role_name=user_role.Name)
                logger.log(level=20, msg='New user successfully created.')
                db.session.commit()
                return jsonify({
                         'status': 'success',
                         'message': 'Successfully created.',
                         'data': new_user.to_dict(),
                         # 'claims': claims
                    }), 201

            except Exception as e:
                msg = f'Creating a new user failed! \nError: {str(e)}'
                logger.log(level=40, msg=msg)
                db.session.rollback()
                return jsonify({
                    'status': 'failed',
                    'message': msg,
                }), 500

        else:
            msg = 'email or/and username already exists.'
            logger.log(level=40, msg=msg)
            return jsonify({
                'status': 'fail',
                'message': msg,
            }), 409

    except Exception as e:
        msg = f'An unexpected error occurred! \nError: {str(e)}'
        logger.log(level=40, msg=msg)
        return jsonify({
            'status': 'failed',
            'message': msg,
        }), 500


@user_service_bp.route('/users', methods=['GET'])
@jwt_required()
def get_users():
    try:
        users = User.query.all()

        if not users:
            return jsonify([], 200)
        users_list = [user.to_dict() for user in users]
        return jsonify(users_list), 200

    except Exception as e:
        msg = f'Failed to return users list! \nError: {str(e)}'
        logger.log(level=40, msg=msg)
        return jsonify({
            'status': 'failed',
            'message': msg,
        }), 500


@user_service_bp.route('/users/<int:user_id>', methods=['GET'])
@jwt_required()
@permission_required()
def get_user_by_id(user_id):
    current_user_id = get_jwt_identity()
    print("current_user_id:", current_user_id)
    try:
        user = User.query.filter_by(Id=user_id).first()
        if not user:
            msg = f"User Id:{user_id} does not found"
            logger.log(level=20, msg=msg)
            return jsonify(None, {"message": msg}), 404,

        return jsonify(f"User Id: {user_id} details:", user.to_dict()), 200

    except Exception as e:
        msg = f"Failed to return user Id:{user_id}. \nError: {str(e)}"
        logger.log(level=40, msg=msg)
        return jsonify({
            'status': 'failed',
            'message': msg,
        }), 500


@user_service_bp.route('/users/<int:user_id>', methods=['PATCH'])
@jwt_required()
@permission_required()
@json_validator(schema=user_update_schema)
def update_user(user_id):
    try:
        current_user_id = get_jwt_identity()
        user = User.query.get(user_id)

        if user is None:
            msg = f"User Id: {user_id} does not found"
            logger.log(level=20, msg=msg)
            return jsonify({
                'status': 'fail',
                'message': msg
            }), 404

        body = request.get_json()
        email = body.get('Email', None)
        password = body.get('Password', None)

        if email is not None:
            existing_user_with_email = User.query.filter_by(Email=email).first()
            if existing_user_with_email and existing_user_with_email.Id != user_id:
                msg = f"Email '{email}' already exists. Please choose a different email."
                logger.log(level=20, msg=msg)
                return jsonify({
                    'status': 'fail',
                    'message': msg
                }), 400
            user.Email = email

        if password is not None:
            user.set_password(password)

        db.session.commit()

        msg = f"User ID: {user_id} details updated successfully. By user ID: {current_user_id}."
        logger.log(level=20, msg=msg + ' User ID: {user_id')
        return jsonify({
            'status': 'success',
            'message': msg,
            'data': user.to_dict(),
        }), 204
    except Exception as e:
        msg = f"Updating user failed! \nError: {str(e)}"
        logger.log(level=40, msg=msg)
        return jsonify({
            'status': 'failed',
            'message': msg
        }), 500


@user_service_bp.route('/users/<int:user_id>', methods=['DELETE'])
@jwt_required()
@permission_required()
def delete_user(user_id):
    try:
        current_user = get_jwt_identity()

        user = User.query.get(user_id)

        if not user:
            msg = f"User Id:{user_id} not found"
            logger.log(level=20, msg=msg)
            return jsonify({
                'status': 'fail',
                'message': msg
            }), 404

        Post.query.filter_by(UserId=user_id).delete()
        Claim.query.filter_by(UserId=user_id).delete()
        Profile.query.filter_by(User_id=user_id).delete()
        Friend.query.filter((Friend.Friend1 == user_id) | (Friend.Friend2 == user_id)).delete()
        FriendRequest.query.filter(
            (FriendRequest.Sender_id == user_id) | (FriendRequest.Receiver_id == user_id)).delete()
        Follower.query.filter((Follower.Follower_id == user_id) | (Follower.Followed_id == user_id)).delete()
        Like.query.filter_by(UserId=user_id).delete()
        Comment.query.filter_by(UserId=user_id).delete()

        db.session.delete(user)

        db.session.commit()

        msg = f"User ID: {user_id} deleted successfully, By user ID: {current_user}."
        logger.log(level=20, msg=msg)
        return jsonify({
            'status': 'success',
            'message': msg
        }), 204

    except IntegrityError as e:
        db.session.rollback()
        msg = f'Deleting user failed! \nError: {str(e)}'
        logger.log(level=40, msg=msg)
        return jsonify({
            'status': 'failed',
            'message': msg
        }), 500

    except Exception as e:
        msg = f'Deleting user failed! \nError: {str(e)}'
        logger.log(level=40, msg=msg)
        return jsonify({
            'status': 'failed',
            'message': msg
        }), 500
