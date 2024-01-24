from datetime import datetime, timedelta
from flask import jsonify
from ..models import Claim, db
from ..logging_config import logger


def create_claims_for_user(user_id, username, email, role_name):
    claims_list = [
        {'Type': 'UserId', 'Value': str(user_id), 'UserId': user_id},
        {'Type': 'Username', 'Value': username, 'UserId': user_id},
        {'Type': 'Email', 'Value': email, 'UserId': user_id},
        {'Type': 'Role', 'Value': role_name, 'UserId': user_id},
    ]
    for item in claims_list:
        claim = Claim(Type=item['Type'], Value=item['Value'], UserId=item['UserId'])
        db.session.add(claim)
    db.session.flush()

