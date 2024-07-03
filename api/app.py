from flask_jwt_extended import JWTManager
from flasgger import Swagger, LazyJSONEncoder
from .logging_config import logger
from flask_sqlalchemy import SQLAlchemy
from flask_bcrypt import Bcrypt
from flask_migrate import Migrate
from flask_cors import CORS
from flask import Flask, render_template, request
from flask_socketio import SocketIO,  join_room, leave_room


app = Flask(__name__)
CORS(app, supports_credentials=True)

app.config['SQLALCHEMY_DATABASE_URI'] = 'mssql+pymssql://naama:nc2024@LAPTOP-V5SE4F0U:1433/FlaskDB'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.config['JSON_AS_ASCII'] = False
app.config['JSONIFY_PRETTYPRINT_REGULAR'] = False

db = SQLAlchemy(app)


bcrypt = Bcrypt(app)
migrate = Migrate(app, db)


app.config['JWT_SECRET_KEY'] = '4a7adff1be5c465bbd6aa3bb84f984c1'
jwt = JWTManager(app)
socketio = SocketIO(app, cors_allowed_origins="*")


app.json_encoder = LazyJSONEncoder

app.config['SQLALCHEMY_ENGINE_OPTIONS'] = {
    'pool_recycle': 299,
    'pool_timeout': 20,
    'pool_pre_ping': True,
    'echo_pool': True,
}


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
from .service.profile_service import profile_service_bp
from .service.notification_service import notifications_service_bp


app.register_blueprint(user_service_bp, db=db)
app.register_blueprint(role_service_bp)
app.register_blueprint(post_service_bp)
app.register_blueprint(friend_service_bp)
app.register_blueprint(follower_service_bp)
app.register_blueprint(comment_service_bp)
app.register_blueprint(friendRequest_service_bp)
app.register_blueprint(like_service_bp)
app.register_blueprint(profile_service_bp)
app.register_blueprint(notifications_service_bp,  url_prefix='/api')


@app.route('/')
def check():
    logger.log(level=20, msg='message..')
    return 'Flask is working :)'


@app.before_request
def before_request():
    request.charset = 'utf-8'


@app.after_request
def after_request(response):
    response.headers["Content-Type"] = "application/json; charset=utf-8"
    return response


@app.route('/index')
def index(user):
    logger.log(level=20, msg='Logger test..')
    return render_template('index.html', name=user)


@socketio.on('connect')
def handle_connect():
    user_id = request.args.get('user_id')
    if user_id:
        join_room(f'user_{user_id}')
        print(f'User {user_id} connected')
    else:
        print('No user_id provided')


@socketio.on('disconnect')
def handle_disconnect():
    user_id = request.args.get('user_id')
    if user_id:
        leave_room(f'user_{user_id}')
        print(f'User {user_id} disconnected')


if __name__ == '__main__':
    socketio.run(app, debug=True)

# @app.route('/api/swagger.json')
# def create_swagger_spec():
#     return jsonify(spec.to_dict())


# if __name__ == '__main__':
#     app.run(debug=True)

