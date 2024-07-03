from sqlalchemy import func
from sqlalchemy import UniqueConstraint
from datetime import datetime
from .app import db
from sqlalchemy_serializer import SerializerMixin
from flask_bcrypt import Bcrypt
from enum import Enum

bcrypt = Bcrypt()


class User(db.Model, SerializerMixin):
    __tablename__ = 'Users'
    serialize_only = ('Id', 'Username', 'Email', 'Role', 'Created_at',)

    Id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    Username = db.Column(db.String(100), unique=True, nullable=False)
    Email = db.Column(db.String(150), unique=True, nullable=False)
    Password = db.Column(db.String(255), nullable=False)
    Created_at = db.Column(db.DateTime, default=datetime.utcnow())
    Role_id = db.Column(db.Integer, db.ForeignKey('Roles.Id'), nullable=False)
    Role = db.relationship("Role")
    Posts = db.relationship('Post', backref='Author', lazy=True)

    def set_password(self, password):
        self.Password = bcrypt.generate_password_hash(password).decode('utf-8')

    def check_password(self, password):
        return bcrypt.check_password_hash(self.Password, password)

    def to_dict(self):
        user_dict = {
            'Id': self.Id,
            'Username': self.Username,
            'Email': self.Email,
            'Role': self.Role.to_dict() if self.Role else None,
            'Created at': self.Created_at,
        }

        return user_dict

    def __repr__(self):
        return '<User: %r>' % self.Username


class Role(db.Model, SerializerMixin):
    __tablename__ = 'Roles'
    serialize_only = ('Id', 'Name')

    Id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    Name = db.Column(db.String(100), unique=True, nullable=False)

    def to_dict(self):
        return {
            'Id': self.Id,
            'Name': self.Name
        }

    def __repr__(self):
        return '<Role name: %r>' % self.Name


class Claim(db.Model):
    __tablename__ = 'Claims'
    serialize_only = ('Id', 'Type', 'Value', 'UserId')

    Id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    Type = db.Column(db.String(100), nullable=False)
    Value = db.Column(db.String(100), nullable=False)
    UserId = db.Column(db.Integer, db.ForeignKey('Users.Id', ondelete='CASCADE'), nullable=False)

    def to_dict(self):
        return {
            'Id': self.Id,
            'Type': self.Type,
            'Value': self.Value,
            'UserId': self.UserId
        }

    def __repr__(self):
        return '<Claim: %r>' % self.Type


class GenderEnum(Enum):
    MALE = 'Male'
    FEMALE = 'Female'


class Profile(db.Model):
    __tablename__ = 'Profiles'
    serialize_only = ('Id', 'Bio', 'Profile_picture', 'Cover_photo', 'Date_of_birth', 'Gender', 'User_id', 'Username', 'Email')

    def __init__(self, Profile_picture_base64='default.jpg', Cover_photo_base64='default_cover.jpg', **kwargs):
        super(Profile, self).__init__(**kwargs)

        self.Profile_picture_base64 = Profile_picture_base64
        self.Cover_photo_base64 = Cover_photo_base64

    Id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    Bio = db.Column(db.Text)
    Profile_picture = db.Column(db.Text, nullable=False, default='default.jpg')
    Cover_photo = db.Column(db.Text, nullable=False, default='default_cover.jpg')
    Date_of_birth = db.Column(db.Date)
    Gender = db.Column(db.Enum(GenderEnum), nullable=True)
    User_id = db.Column(db.Integer, db.ForeignKey('Users.Id'), nullable=False)

    def set_profile_picture_base64(self, image_base64):
        self.Profile_picture_base64 = image_base64

    def get_profile_picture_base64(self):
        return self.Profile_picture_base64

    def set_cover_photo_base64(self, image_base64):
        self.Cover_photo_base64 = image_base64

    def get_cover_photo_base64(self):
        return self.Cover_photo_base64

    #
    def to_dict(self):

        return {
            'Id': self.Id,
            'Bio': self.Bio,
            'Profile_picture': self.Profile_picture,
            'Cover_photo': self.Cover_photo,
            'Date_of_birth': self.Date_of_birth,
            'Gender': self.Gender,

        }

    def __repr__(self):
        return f'<Profile: {self.Id}>'


class Friend(db.Model):
    __tablename__ = 'Friends'
    serialize_only = ('Id', 'Friend1', 'Friend2', 'Created_at')

    Id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    Friend1 = db.Column(db.Integer, db.ForeignKey('Users.Id', ondelete='CASCADE'), nullable=False)
    Friend2 = db.Column(db.Integer, db.ForeignKey('Users.Id', ), nullable=False)
    Created_at = db.Column(db.DateTime, default=datetime.utcnow())

    def to_dict(self, user_id):
        friend_user = User.query.get(self.Friend1) if user_id == self.Friend2 else User.query.get(self.Friend2)

        return {
            'Id': self.Id,
            'Friend1': self.Friend1,
            'Friend2': self.Friend2,
            'Friend_Username': friend_user.Username if friend_user else None,
            'Created_at': self.Created_at,
        }

    def __repr__(self):
        return '<Friend: %r>' % self.Id


class FriendRequest(db.Model):
    __tablename__ = 'FriendRequests'
    serialize_only = ('Sender_id', 'Receiver_id', 'Created_at')

    Id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    Sender_id = db.Column(db.Integer, db.ForeignKey('Users.Id', ondelete='CASCADE'), nullable=False)
    Receiver_id = db.Column(db.Integer, db.ForeignKey('Users.Id',), nullable=False)
    Created_at = db.Column(db.DateTime, default=datetime.utcnow())
    Sender = db.relationship('User', foreign_keys='FriendRequest.Sender_id')
    Receiver = db.relationship('User', foreign_keys='FriendRequest.Receiver_id')

    @staticmethod
    def is_friendRequest(sender_id, receiver_id):
        return FriendRequest.query.filter_by(Sender_id=sender_id, Receiver_id=receiver_id).first() is not None

    @staticmethod
    def exists_request(sender_id, receiver_id):
        return FriendRequest.query.filter(
            ((FriendRequest.Sender_id == sender_id) & (FriendRequest.Receiver_id == receiver_id)) |
            ((FriendRequest.Sender_id == receiver_id) & (FriendRequest.Receiver_id == sender_id))
        ).first() is not None

    @staticmethod
    def is_sender(jwt_user_id, sender_id):
        if sender_id == jwt_user_id:
            return True
        else:
            return False

    def to_dict(self, jwt_user_id):
        sender_dict = {
            'Id': self.Sender.Id,
            'Username': self.Sender.Username,
            'Email': self.Sender.Email,
        }

        receiver_dict = {
            'Id': self.Receiver.Id,
            'Username': self.Receiver.Username,
            'Email': self.Receiver.Email,
        }

        return {
            'Id': self.Id,
            'Sender': sender_dict,
            'Receiver': receiver_dict,
            'Created_at': self.Created_at,
            'exists_request': self.exists_request(jwt_user_id, (self.Receiver_id if jwt_user_id == self.Sender_id else
                                                                self.Sender_id)),
            'is_sender': self.is_sender(jwt_user_id, FriendRequest.Sender_id)
        }

    def __repr__(self):
        return '<Friend request: %r>' % self.Id


class Follower(db.Model):
    __tablename__ = 'Followers'
    serialize_only = ('Follower_id', 'Followed_id', 'Created_at', 'isFollowed')

    Id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    Follower_id = db.Column(db.Integer, db.ForeignKey('Users.Id', ondelete='CASCADE'), nullable=False)
    Followed_id = db.Column(db.Integer, db.ForeignKey('Users.Id', ), nullable=False)
    Created_at = db.Column(db.DateTime, default=datetime.utcnow())

    @property
    def username(self):
        user = User.query.get(self.Follower_id)
        return user.Username if user else None

    @staticmethod
    def is_following(follower_id, followed_id):
        return Follower.query.filter_by(Follower_id=follower_id, Followed_id=followed_id).first() is not None

    def to_dict(self, jwt_user_id):
        return {
            'Follower_id': self.Follower_id,
            'Followed_id': self.Followed_id,
            'Created_at': self.Created_at,
            'Follower_username': self.username,
            'isFollowed': Follower.is_following(jwt_user_id, self.Followed_id),
        }

    def __repr__(self):
        return '<Follower: %r>' % self.Follower_id


class Post(db.Model):
    __tablename__ = 'Posts'
    serialize_only = ('Id', 'Content', 'Date_posted', 'UserId', 'Image_base64',)

    Id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    Content = db.Column(db.Text, nullable=False)
    Date_posted = db.Column(db.DateTime, nullable=False, default=datetime.utcnow())
    UserId = db.Column(db.Integer, db.ForeignKey('Users.Id', ondelete='CASCADE'), nullable=False)
    Image_base64 = db.Column(db.Text, nullable=True)
    Likes = db.relationship('Like', backref='post', lazy=True)
    Comments = db.relationship('Comment', backref='post', lazy=True)

    def add_image_base64(self, image_base64):
        self.Image_base64 = image_base64

    def get_images_base64(self):
        return [self.image_base64] if self.image_base64 else []

    @property
    def username(self):
        user = User.query.get(self.UserId)
        return user.Username if user else None

    def to_dict(self, jwt_user_id):
        isLiked = db.session.query(Like).filter_by(UserId=jwt_user_id, PostId=self.Id).first()

        likes_query = db.session.query(Like).filter_by(post=self).count()
        comments_query = db.session.query(Comment).filter_by(post=self).count()

        return {
            'Id': self.Id,
            'Content': self.Content,
            'Date_posted': self.Date_posted.isoformat(),
            'UserId': self.UserId,
            'Username': self.username,
            'Image_base64': self.Image_base64,
            'Likes': {'count': likes_query},
            'Comments': {'count': comments_query},
            'isLiked': True if isLiked is not None else False
        }

    def __repr__(self):
        return '<Post: %r>' % self.Id


class Like(db.Model):
    __tablename__ = "Likes"
    serialize_only = ('Id', 'UserId', 'PostId')

    Id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    UserId = db.Column(db.Integer, db.ForeignKey('Users.Id',), nullable=False)
    PostId = db.Column(db.Integer, db.ForeignKey('Posts.Id', ), nullable=False)

    def to_dict(self):
        return {
            'Id': self.Id,
            'UserId': self.UserId,
            'PostId': self.PostId,
        }

    def __repr__(self):
        return '<Like: %r>' % self.Id


class Comment(db.Model):
    __tablename__ = "Comments"
    serialize_only = ('Id', 'Content', 'Date_commented', 'UserId', 'PostId')

    Id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    Content = db.Column(db.Text, nullable=False)
    Date_commented = db.Column(db.DateTime, nullable=False, default=datetime.utcnow())
    UserId = db.Column(db.Integer, db.ForeignKey('Users.Id'), nullable=False)
    PostId = db.Column(db.Integer, db.ForeignKey('Posts.Id'), nullable=False)

    def to_dict(self):
        return {
            'Id': self.Id,
            'Content': self.Content,
            'Date_commented': self.Date_commented,
            'UserId': self.UserId,
            'PostId': self.PostId,
        }

    def __repr__(self):
        return '<Comment: %r>' % self.Id


class Notification(db.Model):
    __tablename__ = 'Notifications'

    Id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    UserId = db.Column(db.Integer, db.ForeignKey('Users.Id', ondelete='CASCADE'), nullable=False)
    Message = db.Column(db.String(255), nullable=False)
    Created_at = db.Column(db.DateTime, default=datetime.utcnow)
    Read = db.Column(db.Boolean, default=False)

    def __init__(self, UserId, Message, Read=False):
        self.UserId = UserId
        self.Message = Message
        self.Read = Read

    def to_dict(self):
        return {
            'Id': self.Id,
            'UserId': self.UserId,
            'Message': self.Message,
            'Created_at': self.Created_at.isoformat(),
            'Read': self.Read,

        }

    def __repr__(self):
        return f'<Notification: {self.Message}>'

# with app.app_context():
#     db.create_all()

# @app.before_first_request
# def create_tables():
#     db.create_all()


