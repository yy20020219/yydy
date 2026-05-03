import streamlit as st
import os
from database.models import (
    get_user_by_id, get_user_videos, get_user_favorites,
    get_followers_count, get_following_count
)
from utils.auth import get_current_user, logout_user, require_login

def render_profile():
    require_login()
    user = get_current_user()
    user_data = get_user_by_id(user['id'])
    
    st.markdown('<div class="profile-container">', unsafe_allow_html=True)
    
    st.markdown('<div class="profile-header">', unsafe_allow_html=True)
    
    header_cols = st.columns([1, 3, 1])
    
    with header_cols[0]:
        st.markdown('<div class="profile-avatar">', unsafe_allow_html=True)
        if user_data.get('avatar') and os.path.exists(user_data['avatar']):
            st.image(user_data['avatar'], width=100)
        else:
            st.markdown('<div class="avatar-placeholder-large">👤</div>', unsafe_allow_html=True)
        st.markdown('</div>', unsafe_allow_html=True)
    
    with header_cols[1]:
        st.markdown(f'<h2 class="profile-username">@{user_data["username"]}</h2>', unsafe_allow_html=True)
        
        stats_cols = st.columns(3)
        with stats_cols[0]:
            user_videos = get_user_videos(user['id'])
            st.metric("作品", len(user_videos))
        with stats_cols[1]:
            followers = get_followers_count(user['id'])
            st.metric("粉丝", followers)
        with stats_cols[2]:
            following = get_following_count(user['id'])
            st.metric("关注", following)
    
    with header_cols[2]:
        if st.button("🚪 退出登录", type="secondary", use_container_width=True):
            logout_user()
            st.rerun()
    
    st.markdown('</div>', unsafe_allow_html=True)
    
    if user_data.get('bio'):
        st.markdown(f'<p class="profile-bio">{user_data["bio"]}</p>', unsafe_allow_html=True)
    
    st.markdown('<div class="profile-divider"></div>', unsafe_allow_html=True)
    
    tab1, tab2 = st.tabs(["📹 作品", "❤️ 喜欢"])
    
    with tab1:
        if not user_videos:
            st.markdown('<div class="empty-profile">', unsafe_allow_html=True)
            st.markdown('<h2>📹 还没有作品</h2>', unsafe_allow_html=True)
            st.markdown('<p>快去上传你的第一个视频吧！</p>', unsafe_allow_html=True)
            if st.button("➕ 上传视频", type="primary"):
                st.session_state['current_page'] = 'upload'
                st.rerun()
            st.markdown('</div>', unsafe_allow_html=True)
        else:
            st.markdown('<div class="profile-video-grid">', unsafe_allow_html=True)
            
            cols_per_row = 3
            rows = [user_videos[i:i + cols_per_row] for i in range(0, len(user_videos), cols_per_row)]
            
            for row in rows:
                cols = st.columns(cols_per_row)
                for col_idx, video in enumerate(row):
                    with cols[col_idx]:
                        st.markdown('<div class="profile-thumbnail">', unsafe_allow_html=True)
                        
                        if video.get('thumbnail_path') and os.path.exists(video['thumbnail_path']):
                            st.image(video['thumbnail_path'], use_container_width=True)
                        else:
                            st.markdown('<div class="thumbnail-placeholder">🎬</div>', unsafe_allow_html=True)
                        
                        st.markdown(f'<div class="thumbnail-stats-overlay">❤️ {video["likes_count"]}</div>', unsafe_allow_html=True)
                        st.markdown('</div>', unsafe_allow_html=True)
            
            st.markdown('</div>', unsafe_allow_html=True)
    
    with tab2:
        favorite_videos = get_user_favorites(user['id'])
        
        if not favorite_videos:
            st.markdown('<div class="empty-profile">', unsafe_allow_html=True)
            st.markdown('<h2>❤️ 还没有喜欢的视频</h2>', unsafe_allow_html=True)
            st.markdown('<p>去首页发现更多精彩内容吧！</p>', unsafe_allow_html=True)
            if st.button("🏠 去首页", type="primary"):
                st.session_state['current_page'] = 'home'
                st.rerun()
            st.markdown('</div>', unsafe_allow_html=True)
        else:
            st.markdown('<div class="profile-video-grid">', unsafe_allow_html=True)
            
            cols_per_row = 3
            rows = [favorite_videos[i:i + cols_per_row] for i in range(0, len(favorite_videos), cols_per_row)]
            
            for row in rows:
                cols = st.columns(cols_per_row)
                for col_idx, video in enumerate(row):
                    with cols[col_idx]:
                        st.markdown('<div class="profile-thumbnail">', unsafe_allow_html=True)
                        
                        if video.get('thumbnail_path') and os.path.exists(video['thumbnail_path']):
                            st.image(video['thumbnail_path'], use_container_width=True)
                        else:
                            st.markdown('<div class="thumbnail-placeholder">🎬</div>', unsafe_allow_html=True)
                        
                        st.markdown(f'<div class="thumbnail-author">@{video["username"]}</div>', unsafe_allow_html=True)
                        st.markdown('</div>', unsafe_allow_html=True)
            
            st.markdown('</div>', unsafe_allow_html=True)
    
    st.markdown('</div>', unsafe_allow_html=True)
