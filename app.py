import streamlit as st
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from database.models import init_db
from utils.auth import is_logged_in, get_current_user, logout_user
from utils.video_processor import ensure_dirs

st.set_page_config(
    page_title="Kikkok - 短视频平台",
    page_icon="🎬",
    layout="wide",
    initial_sidebar_state="collapsed"
)

def load_css():
    css_file = os.path.join(os.path.dirname(__file__), 'static', 'style.css')
    if os.path.exists(css_file):
        with open(css_file, 'r', encoding='utf-8') as f:
            st.markdown(f'<style>{f.read()}</style>', unsafe_allow_html=True)

def init_app():
    init_db()
    ensure_dirs()
    load_css()
    
    if 'current_video_index' not in st.session_state:
        st.session_state['current_video_index'] = 0
    if 'show_comments' not in st.session_state:
        st.session_state['show_comments'] = False
    if 'current_comment_video' not in st.session_state:
        st.session_state['current_comment_video'] = None

def render_navbar():
    user = get_current_user()
    
    nav_cols = st.columns([1, 1, 1, 1, 1])
    
    with nav_cols[0]:
        if st.button("🏠 首页", use_container_width=True, key="nav_home"):
            st.session_state['current_page'] = 'home'
            st.rerun()
    
    with nav_cols[1]:
        if st.button("🔍 发现", use_container_width=True, key="nav_discover"):
            st.session_state['current_page'] = 'discover'
            st.rerun()
    
    with nav_cols[2]:
        if st.button("➕ 拍摄", use_container_width=True, key="nav_upload"):
            st.session_state['current_page'] = 'upload'
            st.rerun()
    
    with nav_cols[3]:
        if st.button("💬 消息", use_container_width=True, key="nav_messages"):
            st.session_state['current_page'] = 'messages'
            st.rerun()
    
    with nav_cols[4]:
        if st.button("👤 我", use_container_width=True, key="nav_profile"):
            st.session_state['current_page'] = 'profile'
            st.rerun()

def render_login_page():
    st.markdown('<div class="login-container">', unsafe_allow_html=True)
    
    st.markdown('<h1 class="app-title">🎬 Kikkok</h1>', unsafe_allow_html=True)
    st.markdown('<p class="app-subtitle">发现精彩，分享生活</p>', unsafe_allow_html=True)
    
    tab1, tab2 = st.tabs(["登录", "注册"])
    
    with tab1:
        st.markdown('<div class="auth-form">', unsafe_allow_html=True)
        login_username = st.text_input("用户名", key="login_username", placeholder="请输入用户名")
        login_password = st.text_input("密码", type="password", key="login_password", placeholder="请输入密码")
        
        from utils.auth import login_user
        
        if st.button("登录", use_container_width=True, type="primary"):
            if login_username and login_password:
                if login_user(login_username, login_password):
                    st.session_state['current_page'] = 'home'
                    st.rerun()
                else:
                    st.error("用户名或密码错误")
            else:
                st.warning("请输入用户名和密码")
        st.markdown('</div>', unsafe_allow_html=True)
    
    with tab2:
        st.markdown('<div class="auth-form">', unsafe_allow_html=True)
        reg_username = st.text_input("用户名", key="reg_username", placeholder="请输入用户名")
        reg_password = st.text_input("密码", type="password", key="reg_password", placeholder="请输入密码")
        reg_password_confirm = st.text_input("确认密码", type="password", key="reg_password_confirm", placeholder="请再次输入密码")
        reg_bio = st.text_area("个人简介", key="reg_bio", placeholder="介绍一下自己吧...", max_chars=200)
        
        from utils.auth import register_user
        from utils.video_processor import save_uploaded_avatar
        
        avatar_file = st.file_uploader("选择头像", type=['jpg', 'jpeg', 'png'], key="reg_avatar")
        
        if st.button("注册", use_container_width=True, type="primary"):
            if not reg_username or not reg_password:
                st.warning("请输入用户名和密码")
            elif reg_password != reg_password_confirm:
                st.warning("两次输入的密码不一致")
            else:
                avatar_path = ''
                if avatar_file is not None:
                    avatar_path = save_uploaded_avatar(avatar_file)
                
                user_id, error = register_user(reg_username, reg_password, avatar_path, reg_bio)
                if user_id:
                    st.success("注册成功！")
                    st.session_state['current_page'] = 'home'
                    st.rerun()
                else:
                    st.error(error)
        st.markdown('</div>', unsafe_allow_html=True)
    
    st.markdown('</div>', unsafe_allow_html=True)

def render_home_page():
    from pages.home import render_feed
    render_feed()

def render_discover_page():
    from pages.discover import render_discover
    render_discover()

def render_upload_page():
    from pages.upload import render_upload
    render_upload()

def render_messages_page():
    from pages.messages import render_messages
    render_messages()

def render_profile_page():
    from pages.profile import render_profile
    render_profile()

def main():
    init_app()
    
    if 'current_page' not in st.session_state:
        st.session_state['current_page'] = 'home'
    
    if not is_logged_in():
        render_login_page()
    else:
        current_page = st.session_state.get('current_page', 'home')
        
        if current_page == 'home':
            render_home_page()
        elif current_page == 'discover':
            render_discover_page()
        elif current_page == 'upload':
            render_upload_page()
        elif current_page == 'messages':
            render_messages_page()
        elif current_page == 'profile':
            render_profile_page()
        else:
            render_home_page()
        
        st.markdown('<div class="navbar-spacer"></div>', unsafe_allow_html=True)
        render_navbar()

if __name__ == "__main__":
    main()
