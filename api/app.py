from flask import Flask, request, render_template, jsonify, send_from_directory
from flask_jwt_extended import create_access_token, get_jwt_identity, jwt_required, JWTManager
from datetime import datetime, timedelta
from flasgger import Swagger, LazyJSONEncoder
from flasgger.utils import swag_from
from .logging_config import logger
from .middleware.jwt_decorators import admin_required, json_validator
from flask_sqlalchemy import SQLAlchemy
from flask_bcrypt import Bcrypt
from flask_migrate import Migrate
from sqlalchemy.exc import SQLAlchemyError
from flask_cors import CORS

app = Flask(__name__)
CORS(app)
# CORS(app, resources={r"/users/<int:user_id>/*": {"origins": "http://localhost:3000"}})
app.config['SQLALCHEMY_DATABASE_URI'] = 'mssql+pymssql://naama:nc2000@LAPTOP-V5SE4F0U:1433/FlaskDB'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.config['JSON_AS_ASCII'] = False
db = SQLAlchemy(app)
bcrypt = Bcrypt(app)
migrate = Migrate(app, db)

from .models import User, Role, Claim

app.config['JWT_SECRET_KEY'] = '4a7adff1be5c465bbd6aa3bb84f984c1'
jwt = JWTManager(app)

app.json_encoder = LazyJSONEncoder



swagger = Swagger(app, template={
    "swaggerUiPrefix": "/docs"
})


# @app.route('/swagger.json')
# def create_swagger_spec():
#     return jsonify(swagger(app))
#
#
# @app.route('/flasgger_static/<path:filename>')
# def send_static(filename):
#     return send_from_directory('flasgger_static', filename)


from .service.user_service import user_service_bp
from .service.role_service import role_service_bp
from .service.post_service import post_service_bp
from .service.friend_service import friend_service_bp
from .service.follower_service import follower_service_bp
from .service.comment_service import comment_service_bp
from .service.friendRequest_service import friendRequest_service_bp
from .service.like_service import like_service_bp
from .service.profile_service import profile_bp


app.register_blueprint(user_service_bp, db=db)
app.register_blueprint(role_service_bp)
app.register_blueprint(post_service_bp)
app.register_blueprint(friend_service_bp)
app.register_blueprint(follower_service_bp)
app.register_blueprint(comment_service_bp)
app.register_blueprint(friendRequest_service_bp)
app.register_blueprint(like_service_bp)
app.register_blueprint(profile_bp)


@app.route('/test', methods=["GET"])
def show_user():
    user = User.query.filter_by(Username='bb').join(Role).first()
    # print(user.Role)
    if user is None:
        return jsonify('not exist'), 404
    return jsonify(user.to_dict()), 200


login_schema = {
    "type": "object",
    "properties": {
        "Username": {"type": "string"},
        "Password": {"type": "string"},
    },
    "required": ["Username", "Password"]
}


@app.route('/example', methods=["GET"])
def example_route():
    """
    Example Endpoint
    ---
    responses:
      200:
        description: A successful response
        content:
          application/json:
            example: {"message": "Hello, Swagger!"}
    """
    return jsonify({"message": "Hello, Swagger!"})


@app.route("/login", methods=["POST"])
@json_validator(schema=login_schema)
@swag_from({
    'summary': 'User login',
    'description': 'Authenticate a user and get an access token',
    'requestBody': {
        'description': 'User credentials',
        'content': {
            'application/json': {
                'example': {'Username': 'example_user', 'Password': 'example_password'}
            }
        }
    },
    'responses': {
        200: {
            'description': 'Login successful',
            'content': {
                'application/json': {
                    'example': {'access_token': 'example_token', 'type': 'Bearer', 'iat': 'example_iat', 'exp': 'example_exp'}
                }
            }
        },
        404: {
            'description': 'User not found'
        },
        500: {
            'description': 'Database error or unexpected error'
        }
    }
})
def login():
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
        return jsonify(access_token=access_token, type='Bearer', iat=iat, exp=exp), 200

    except SQLAlchemyError as e:
        msg = f"Database error during login: {str(e)}"
        logger.log(level=40, msg=msg)
        return jsonify({"Error": msg}), 500

    except Exception as e:
        msg = f"An unexpected error occurred during login: {str(e)}"
        logger.log(level=40, msg=msg)
        return jsonify({"Error": msg}), 500


@app.route('/protected', methods=["GET"])
@jwt_required()
@admin_required()
def protected():
    """
        Protected endpoint
        ---
        responses:
          200:
            description: User is authenticated
          401:
            description: Unauthorized access
        """
    current_user1 = get_jwt_identity()
    logger.log(level=40, msg='message..')
    return jsonify(user_id=current_user1), 200


@app.route('/')
def check():
    logger.log(level=20, msg='message..')
    return 'Flask is working :)'


@app.route('/index')
def index():
    logger.log(level=20, msg='Logger test..')
    return render_template('index.html', name='Naama')

#
# @app.route('/api/swagger.json')
# def create_swagger_spec():
#     return jsonify(spec.to_dict())


if __name__ == '__main__':
    app.run(debug=True)
