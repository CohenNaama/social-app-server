from sqlalchemy import func
from sqlalchemy import UniqueConstraint
from datetime import datetime
from .app import db
from sqlalchemy_serializer import SerializerMixin
from flask_bcrypt import Bcrypt
from enum import Enum

bcrypt = Bcrypt()


class User(db.Model, SerializerMixin):
    """
       User model to store user details.

       Attributes:
           Id (int): Primary key, auto-increment.
           Username (str): Unique username.
           Email (str): Unique email address.
           Password (str): Hashed password.
           Created_at (datetime): Timestamp of user creation.
           Role_id (int): Foreign key referencing Role.
           Role (relationship): Relationship to Role model.
           Posts (relationship): Relationship to Post model.
       """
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
        """
              Set the user's password.

              Args:
                  password (str): Plain text password.
              """
        self.Password = bcrypt.generate_password_hash(password).decode('utf-8')

    def check_password(self, password):
        """
               Check the user's password.

               Args:
                   password (str): Plain text password.

               Returns:
                   bool: True if the password matches, False otherwise.
               """
        return bcrypt.check_password_hash(self.Password, password)

    def to_dict(self):
        """
              Convert the user object to a dictionary.

              Returns:
                  dict: Dictionary representation of the user.
              """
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
    """
    Role model to store different roles within the application.

    Attributes:
        Id (int): Primary key, auto-increment.
        Name (str): Name of the role, must be unique.
    """
    __tablename__ = 'Roles'
    serialize_only = ('Id', 'Name')

    Id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    Name = db.Column(db.String(100), unique=True, nullable=False)

    def to_dict(self):
        """
        Convert the role object to a dictionary.

        Returns:
            dict: Dictionary representation of the role.
        """
        return {
            'Id': self.Id,
            'Name': self.Name
        }

    def __repr__(self):
        return '<Role name: %r>' % self.Name


class Claim(db.Model):
    """
    Claim model to store user claims.

    Attributes:
        Id (int): Primary key, auto-increment.
        Type (str): Type of the claim.
        Value (str): Value of the claim.
        UserId (int): Foreign key referencing the user.
    """
    __tablename__ = 'Claims'
    serialize_only = ('Id', 'Type', 'Value', 'UserId')

    Id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    Type = db.Column(db.String(100), nullable=False)
    Value = db.Column(db.String(100), nullable=False)
    UserId = db.Column(db.Integer, db.ForeignKey('Users.Id', ondelete='CASCADE'), nullable=False)

    def to_dict(self):
        """
        Convert the claim object to a dictionary.

        Returns:
            dict: Dictionary representation of the claim.
        """
        return {
            'Id': self.Id,
            'Type': self.Type,
            'Value': self.Value,
            'UserId': self.UserId
        }

    def __repr__(self):
        return '<Claim: %r>' % self.Type


class GenderEnum(Enum):
    """
      Enumeration for gender.

      Attributes:
          MALE (str): Male gender.
          FEMALE (str): Female gender.
      """
    MALE = 'Male'
    FEMALE = 'Female'


class Profile(db.Model):
    """
    Profile model to store user profile information.

    Attributes:
        Id (int): Primary key, auto-increment.
        Bio (str): User bio.
        Profile_picture (str): Base64 encoded profile picture.
        Cover_photo (str): Base64 encoded cover photo.
        Date_of_birth (date): User's date of birth.
        Gender (GenderEnum): User's gender.
        User_id (int): Foreign key referencing the user.
    """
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
        """
               Set the profile picture in base64 format.

               Args:
                   image_base64 (str): Base64 encoded profile picture.
               """
        self.Profile_picture_base64 = image_base64

    def get_profile_picture_base64(self):
        """
        Get the profile picture in base64 format.

        Returns:
            str: Base64 encoded profile picture.
        """

        return self.Profile_picture_base64

    def set_cover_photo_base64(self, image_base64):
        """
        Set the cover photo in base64 format.

        Args:
            image_base64 (str): Base64 encoded cover photo.
        """
        self.Cover_photo_base64 = image_base64

    def get_cover_photo_base64(self):
        """
        Get the cover photo in base64 format.

        Returns:
            str: Base64 encoded cover photo.
        """
        return self.Cover_photo_base64

    #
    def to_dict(self):
        """
        Convert the profile object to a dictionary.

        Returns:
            dict: Dictionary representation of the profile.
        """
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
    """
    Friend model to store friend relationships between users.

    Attributes:
        Id (int): Primary key, auto-increment.
        Friend1 (int): Foreign key referencing the first user in the friendship.
        Friend2 (int): Foreign key referencing the second user in the friendship.
        Created_at (datetime): Timestamp when the friendship was created.
    """
    __tablename__ = 'Friends'
    serialize_only = ('Id', 'Friend1', 'Friend2', 'Created_at')

    Id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    Friend1 = db.Column(db.Integer, db.ForeignKey('Users.Id', ondelete='CASCADE'), nullable=False)
    Friend2 = db.Column(db.Integer, db.ForeignKey('Users.Id', ), nullable=False)
    Created_at = db.Column(db.DateTime, default=datetime.utcnow())

    def to_dict(self, user_id):
        """
        Convert the friend object to a dictionary.

        Args:
            user_id (int): ID of the current user.

        Returns:
            dict: Dictionary representation of the friend relationship.
        """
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
    """
    FriendRequest model to store friend requests between users.

    Attributes:
        Id (int): Primary key, auto-increment.
        Sender_id (int): Foreign key referencing the sender of the friend request.
        Receiver_id (int): Foreign key referencing the receiver of the friend request.
        Created_at (datetime): Timestamp when the friend request was created.
        Sender (relationship): Relationship to the sender user.
        Receiver (relationship): Relationship to the receiver user.
    """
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
        """
        Check if a friend request exists between two users.

        Args:
            sender_id (int): ID of the sender.
            receiver_id (int): ID of the receiver.

        Returns:
            bool: True if the friend request exists, False otherwise.
        """
        return FriendRequest.query.filter_by(Sender_id=sender_id, Receiver_id=receiver_id).first() is not None

    @staticmethod
    def exists_request(sender_id, receiver_id):
        """
        Check if a friend request exists between two users in either direction.

        Args:
            sender_id (int): ID of one user.
            receiver_id (int): ID of the other user.

        Returns:
            bool: True if a friend request exists in either direction, False otherwise.
        """
        return FriendRequest.query.filter(
            ((FriendRequest.Sender_id == sender_id) & (FriendRequest.Receiver_id == receiver_id)) |
            ((FriendRequest.Sender_id == receiver_id) & (FriendRequest.Receiver_id == sender_id))
        ).first() is not None

    @staticmethod
    def is_sender(jwt_user_id, sender_id):
        """
        Check if the current user is the sender of the friend request.

        Args:
            jwt_user_id (int): ID of the current user.
            sender_id (int): ID of the sender.

        Returns:
            bool: True if the current user is the sender, False otherwise.
        """
        if sender_id == jwt_user_id:
            return True
        else:
            return False

    def to_dict(self, jwt_user_id):
        """
        Convert the friend request object to a dictionary.

        Args:
            jwt_user_id (int): ID of the current user.

        Returns:
            dict: Dictionary representation of the friend request.
        """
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
    """
    Follower model to store follower relationships between users.

    Attributes:
        Id (int): Primary key, auto-increment.
        Follower_id (int): Foreign key referencing the follower user.
        Followed_id (int): Foreign key referencing the followed user.
        Created_at (datetime): Timestamp when the follower relationship was created.
    """
    __tablename__ = 'Followers'
    serialize_only = ('Follower_id', 'Followed_id', 'Created_at', 'isFollowed')

    Id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    Follower_id = db.Column(db.Integer, db.ForeignKey('Users.Id', ondelete='CASCADE'), nullable=False)
    Followed_id = db.Column(db.Integer, db.ForeignKey('Users.Id', ), nullable=False)
    Created_at = db.Column(db.DateTime, default=datetime.utcnow())

    @property
    def username(self):
        """
        Get the username of the follower.

        Returns:
            str: Username of the follower.
        """
        user = User.query.get(self.Follower_id)
        return user.Username if user else None

    @staticmethod
    def is_following(follower_id, followed_id):
        """
        Check if a follower relationship exists between two users.

        Args:
            follower_id (int): ID of the follower.
            followed_id (int): ID of the followed user.

        Returns:
            bool: True if the follower relationship exists, False otherwise.
        """
        return Follower.query.filter_by(Follower_id=follower_id, Followed_id=followed_id).first() is not None

    def to_dict(self, jwt_user_id):
        """
        Convert the follower object to a dictionary.

        Args:
            jwt_user_id (int): ID of the current user.

        Returns:
            dict: Dictionary representation of the follower relationship.
        """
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
    """
    Post model to store user posts.

    Attributes:
        Id (int): Primary key, auto-increment.
        Content (str): Content of the post.
        Date_posted (datetime): Timestamp when the post was created.
        UserId (int): Foreign key referencing the user who created the post.
        Image_base64 (str): Base64 encoded image associated with the post.
        Likes (relationship): Relationship to the likes associated with the post.
        Comments (relationship): Relationship to the comments associated with the post.
    """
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
        """
        Add an image to the post in base64 format.

        Args:
            image_base64 (str): Base64 encoded image.
        """
        self.Image_base64 = image_base64

    def get_images_base64(self):
        """
        Get the image associated with the post in base64 format.

        Returns:
            list: List containing the base64 encoded image.
        """
        return [self.image_base64] if self.image_base64 else []

    @property
    def username(self):
        """
        Get the username of the user who created the post.

        Returns:
            str: Username of the user.
        """
        user = User.query.get(self.UserId)
        return user.Username if user else None

    def to_dict(self, jwt_user_id):
        """
        Convert the post object to a dictionary.

        Args:
            jwt_user_id (int): ID of the current user.

        Returns:
            dict: Dictionary representation of the post.
        """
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
    """
    Like model to store likes on posts.

    Attributes:
        Id (int): Primary key, auto-increment.
        UserId (int): Foreign key referencing the user who liked the post.
        PostId (int): Foreign key referencing the post that was liked.
    """
    __tablename__ = "Likes"
    serialize_only = ('Id', 'UserId', 'PostId')

    Id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    UserId = db.Column(db.Integer, db.ForeignKey('Users.Id',), nullable=False)
    PostId = db.Column(db.Integer, db.ForeignKey('Posts.Id', ), nullable=False)

    def to_dict(self):
        """
        Convert the like object to a dictionary.

        Returns:
            dict: Dictionary representation of the like.
        """
        return {
            'Id': self.Id,
            'UserId': self.UserId,
            'PostId': self.PostId,
        }

    def __repr__(self):
        return '<Like: %r>' % self.Id


class Comment(db.Model):
    """
    Comment model to store comments on posts.

    Attributes:
        Id (int): Primary key, auto-increment.
        Content (str): Content of the comment.
        Date_commented (datetime): Timestamp when the comment was created.
        UserId (int): Foreign key referencing the user who created the comment.
        PostId (int): Foreign key referencing the post that was commented on.
    """
    __tablename__ = "Comments"
    serialize_only = ('Id', 'Content', 'Date_commented', 'UserId', 'PostId')

    Id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    Content = db.Column(db.Text, nullable=False)
    Date_commented = db.Column(db.DateTime, nullable=False, default=datetime.utcnow())
    UserId = db.Column(db.Integer, db.ForeignKey('Users.Id'), nullable=False)
    PostId = db.Column(db.Integer, db.ForeignKey('Posts.Id'), nullable=False)

    def to_dict(self):
        """
        Convert the comment object to a dictionary.

        Returns:
            dict: Dictionary representation of the comment.
        """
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
    """
    Notification model to store user notifications.

    Attributes:
        Id (int): Primary key, auto-increment.
        UserId (int): Foreign key referencing the user who receives the notification.
        Message (str): Notification message.
        Created_at (datetime): Timestamp when the notification was created.
        Read (bool): Whether the notification has been read.
    """
    __tablename__ = 'Notifications'
    serialize_only = ('Id', 'UserId', 'Message', 'Created_at', 'Read')

    Id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    UserId = db.Column(db.Integer, db.ForeignKey('Users.Id', ondelete='CASCADE'), nullable=False)
    Message = db.Column(db.String(255), nullable=False)
    Created_at = db.Column(db.DateTime, default=datetime.utcnow)
    Read = db.Column(db.Boolean, default=False)

    def __init__(self, UserId, Message, Read=False):
        """
        Initialize a new notification.

        Args:
            UserId (int): ID of the user who receives the notification.
            Message (str): Notification message.
            Read (bool): Whether the notification has been read, defaults to False.
        """
        self.UserId = UserId
        self.Message = Message
        self.Read = Read

    def to_dict(self):
        """
        Convert the notification object to a dictionary.

        Returns:
            dict: Dictionary representation of the notification.
        """
        return {
            'Id': self.Id,
            'UserId': self.UserId,
            'Message': self.Message,
            'Created_at': self.Created_at.isoformat(),
            'Read': self.Read,

        }

    def __repr__(self):
        return f'<Notification: {self.Message}>'


class Message(db.Model):
    """
    Message model to store chat messages between users.

    Attributes:
        Id (int): Primary key, auto-increment.
        Sender_id (int): Foreign key referencing the user who sent the message.
        Recipient_id (int): Foreign key referencing the user who receives the message.
        Content (str): Content of the message.
        Created_at (datetime): Timestamp when the message was sent.
        Read (bool): Whether the message has been read by the recipient.
    """
    __tablename__ = 'Messages'
    serialize_only = ('Id', 'Sender_id', 'Recipient_id', 'Content', 'Created_at', 'Read')

    Id = db.Column(db.Integer, primary_key=True)
    Sender_id = db.Column(db.Integer, db.ForeignKey('Users.Id'), nullable=False)
    Recipient_id = db.Column(db.Integer, db.ForeignKey('Users.Id'), nullable=False)
    Content = db.Column(db.String(1000), nullable=False)
    Created_at = db.Column(db.DateTime, index=True, default=datetime.utcnow)
    Read = db.Column(db.Boolean, default=False)

    def to_dict(self):
        """
        Convert the message object to a dictionary.

        Returns:
            dict: Dictionary representation of the message.
        """
        return {
            'Id': self.Id,
            'Sender_id': self.Sender_id,
            'Recipient_id': self.Recipient_id,
            'Content': self.Content,
            'Created_at': self.Created_at.isoformat(),
            'Read': self.Read
        }

    def __repr__(self):
        return f'<Message from {self.Sender_id} to {self.Recipient_id}>'


# with app.app_context():
#     db.create_all()

# @app.before_first_request
# def create_tables():
#     db.create_all()


