from flask import request
from flask_socketio import join_room, leave_room, emit
from ..sockets import socketio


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


@socketio.on('join')
def on_join(data):
    print("Received data for join event:", data)
    try:
        room = data['room'] if isinstance(data, dict) else data
        username = 'Anonymous'
        join_room(room)
        emit('room_status', f'{username} has entered the room.', room=room)
    except KeyError as e:
        print(f"KeyError: {str(e)} - Received data: {data}")
        emit('error', {'error': 'Data should contain a "room" key'})


@socketio.on('leave')
def on_leave(data):
    print("Received data for leave event:", data)
    try:
        room = data['room'] if isinstance(data, dict) else data
        leave_room(room)
        emit('room_status', f'{room} has left the room.', room=room)
    except KeyError as e:
        print(f"KeyError: {str(e)} - Received data: {data}")
        emit('error', {'error': 'Data should contain a "room" key'})


@socketio.on('send_message')
def handle_send_message(data):
    recipient_id = data.get('recipient_id')
    if recipient_id:
        emit('receive_message', data, room=f"user_{recipient_id}")
        print("recipient_room:", recipient_id)
    else:
        emit('error', {'error': 'Recipient ID is missing'})
        print("recipient_room_else:", recipient_id)
