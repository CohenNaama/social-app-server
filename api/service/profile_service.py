from flask import Blueprint, request, jsonify
from ..models import db, Profile, User
from ..logging_config import logger
from sqlalchemy.exc import SQLAlchemyError
from flask_jwt_extended import jwt_required, get_jwt_identity
from ..middleware.helpers import profile_schema
from ..middleware.jwt_decorators import json_validator, permission_required


profile_service_bp = Blueprint('profile', __name__)


@profile_service_bp.route('/users/<int:user_id>/profile', methods=['POST'])
@jwt_required()
@json_validator(profile_schema)
def create_profile(user_id):
    try:
        body = request.get_json()

        user_profile = Profile.query.filter_by(User_id=user_id).first()

        if user_profile:
            msg = 'Profile already exists for this user.'
            return jsonify({
                'status': 'fail',
                'message': msg,
            }), 409

        bio = body.get('Bio', None)
        profile_picture = body.get('Profile_picture', None)
        cover_photo = body.get('Cover_photo', None)
        date_of_birth = body.get('Date_of_birth', None)
        gender = body.get('Gender', None)

        new_profile = Profile(
            User_id=user_id,
            Bio=bio,
            Profile_picture=profile_picture,
            Cover_photo=cover_photo,
            Date_of_birth=date_of_birth,
            Gender=gender
        )

        db.session.add(new_profile)
        db.session.commit()

        response_data = {
            'status': 'success',
            'message': 'Profile successfully created.',
            'data': {
                'Id': new_profile.Id,
                'Bio': new_profile.Bio,
                'Profile_picture': new_profile.Profile_picture,
                'Cover_photo': new_profile.Cover_photo,
                'Date_of_birth': new_profile.Date_of_birth,
                'Gender': new_profile.Gender.value if new_profile.Gender else None,
                'User_id': new_profile.User_id
            }
        }

        return jsonify(response_data), 201

    except Exception as e:
        msg = f'An unexpected error occurred! \nError: {str(e)}'
        db.session.rollback()
        return jsonify({
            'status': 'failed',
            'message': msg,
        }), 500


@profile_service_bp.route('/users/<int:user_id>/profile', methods=['Get'])
def get_profile_by_id(user_id):
    try:
        profile = db.session.query(Profile, User.Username, User.Email) \
            .join(User, User.Id == Profile.User_id) \
            .filter(Profile.User_id == user_id) \
            .first()

        if not profile:
            msg = f"Profile User Id:{user_id} is not found."
            logger.log(level=20, msg=msg)
            return jsonify({"status": "failed", "message": msg}), 404

        profile_data, username, email = profile
        profile_dict = profile_data.to_dict()
        profile_dict['Gender'] = profile_data.Gender.value if profile_data.Gender else None
        profile_dict['Username'] = username
        profile_dict['Email'] = email

        return jsonify({"status": "success", "Profile": profile_dict}), 200

    except SQLAlchemyError as e:
        msg = f"Failed to retrieve profile user ID: {user_id}. \nError: {str(e)}"
        logger.log(level=40, msg=msg)
        return jsonify({'status': 'failed', 'message': msg}), 500

    except Exception as e:
        msg = f"Failed to retrieve profile user ID: {user_id}. \nError: {str(e)}"
        logger.log(level=40, msg=msg)
        return jsonify({'error': msg}), 500


@profile_service_bp.route('/users/<int:user_id>/profile', methods=['PATCH'])
@jwt_required()
@permission_required()
# @json_validator(profile_schema)
def update_profile(user_id):
    try:
        profile = Profile.query.filter_by(User_id=user_id).first()
        if not profile:
            msg = f"Profile not found for the specified User_id!"
            logger.log(level=20, msg=msg)
            return jsonify({"status": "failed", "message": msg}), 404

        profile_data = request.json

        if 'Bio' in profile_data:
            profile.Bio = profile_data['Bio']
        if 'Profile_picture' in profile_data:
            profile.Profile_picture = profile_data['Profile_picture']
        if 'Cover_photo' in profile_data:
            profile.Cover_photo = profile_data['Cover_photo']
        if 'Date_of_birth' in profile_data:
            profile.Date_of_birth = profile_data['Date_of_birth']
        if 'Gender' in profile_data:
            profile.Gender = profile_data['Gender']

        db.session.commit()

        msg = f"Profile updated successfully!"
        logger.log(level=20, msg=msg)
        return jsonify({"status": "success", "message": msg}), 204

    except SQLAlchemyError as e:
        msg = f"Failed to update profile. \nError: {str(e)}"
        logger.log(level=40, msg=msg)
        return jsonify({'status': 'failed', 'message': msg}), 500

    except Exception as e:
        msg = f"Failed to update profile. \nError: {str(e)}"
        logger.log(level=40, msg=msg)
        return jsonify({'error': msg}), 500
