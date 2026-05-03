import hashlib
import streamlit as st
from database.models import get_user_by_username, create_user, get_user_by_id

def hash_password(password):
    return hashlib.sha256(password.encode()).hexdigest()

def verify_password(password, hashed_password):
    return hash_password(password) == hashed_password

def login_user(username, password):
    user = get_user_by_username(username)
    if user and verify_password(password, user['password']):
        st.session_state['user'] = {
            'id': user['id'],
            'username': user['username'],
            'avatar': user.get('avatar', ''),
            'bio': user.get('bio', '')
        }
        return True
    return False

def register_user(username, password, avatar='', bio=''):
    if not username or not password:
        return None, "用户名和密码不能为空"
    
    existing_user = get_user_by_username(username)
    if existing_user:
        return None, "用户名已存在"
    
    hashed_password = hash_password(password)
    user_id = create_user(username, hashed_password, avatar, bio)
    
    if user_id:
        user = get_user_by_id(user_id)
        st.session_state['user'] = {
            'id': user['id'],
            'username': user['username'],
            'avatar': user.get('avatar', ''),
            'bio': user.get('bio', '')
        }
        return user_id, None
    return None, "注册失败，请重试"

def logout_user():
    if 'user' in st.session_state:
        del st.session_state['user']
    if 'current_video_index' in st.session_state:
        del st.session_state['current_video_index']

def get_current_user():
    return st.session_state.get('user', None)

def is_logged_in():
    return 'user' in st.session_state and st.session_state['user'] is not None

def require_login():
    if not is_logged_in():
        st.error("请先登录")
        st.stop()
