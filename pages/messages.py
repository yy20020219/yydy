import streamlit as st
import os
from database.models import (
    get_notifications, get_unread_notifications_count,
    mark_notification_read, get_user_by_id
)
from utils.auth import get_current_user, require_login

def render_messages():
    require_login()
    user = get_current_user()
    
    st.markdown('<div class="messages-container">', unsafe_allow_html=True)
    
    st.markdown('<h1 class="page-title">💬 消息</h1>', unsafe_allow_html=True)
    
    tab1, tab2 = st.tabs(["通知", "私信"])
    
    with tab1:
        unread_count = get_unread_notifications_count(user['id'])
        if unread_count > 0:
            st.markdown(f'<div class="unread-badge">{unread_count} 条未读消息</div>', unsafe_allow_html=True)
        
        notifications = get_notifications(user['id'], limit=50)
        
        if not notifications:
            st.markdown('<div class="empty-messages">', unsafe_allow_html=True)
            st.markdown('<h2>🔔 暂无通知</h2>', unsafe_allow_html=True)
            st.markdown('<p>当有人点赞、评论或关注你时，会在这里显示</p>', unsafe_allow_html=True)
            st.markdown('</div>', unsafe_allow_html=True)
        else:
            st.markdown('<div class="notifications-list">', unsafe_allow_html=True)
            
            for notif in notifications:
                notif_class = "notification-item"
                if notif['read'] == 0:
                    notif_class += " unread"
                
                st.markdown(f'<div class="{notif_class}">', unsafe_allow_html=True)
                
                notif_cols = st.columns([1, 5, 1])
                
                with notif_cols[0]:
                    if notif.get('actor_avatar') and os.path.exists(notif['actor_avatar']):
                        st.image(notif['actor_avatar'], width=45)
                    else:
                        st.markdown('<div class="avatar-placeholder">👤</div>', unsafe_allow_html=True)
                
                with notif_cols[1]:
                    actor_name = notif.get('actor_username', '有人')
                    
                    if notif['type'] == 'like':
                        st.markdown(f'<span class="notif-text"><strong>@{actor_name}</strong> 赞了你的视频</span>', unsafe_allow_html=True)
                    elif notif['type'] == 'comment':
                        st.markdown(f'<span class="notif-text"><strong>@{actor_name}</strong> 评论了你的视频</span>', unsafe_allow_html=True)
                    elif notif['type'] == 'follow':
                        st.markdown(f'<span class="notif-text"><strong>@{actor_name}</strong> 关注了你</span>', unsafe_allow_html=True)
                    else:
                        st.markdown(f'<span class="notif-text">系统通知</span>', unsafe_allow_html=True)
                    
                    st.markdown(f'<span class="notif-time">{notif["created_at"][:16]}</span>', unsafe_allow_html=True)
                
                with notif_cols[2]:
                    if notif['read'] == 0:
                        if st.button("已读", key=f"read_{notif['id']}"):
                            mark_notification_read(notif['id'])
                            st.rerun()
                
                st.markdown('</div>', unsafe_allow_html=True)
            
            st.markdown('</div>', unsafe_allow_html=True)
            
            if unread_count > 0:
                if st.button("全部标为已读", type="secondary", use_container_width=True):
                    for notif in notifications:
                        if notif['read'] == 0:
                            mark_notification_read(notif['id'])
                    st.rerun()
    
    with tab2:
        st.markdown('<div class="empty-messages">', unsafe_allow_html=True)
        st.markdown('<h2>💬 私信功能</h2>', unsafe_allow_html=True)
        st.markdown('<p>私信功能即将上线，敬请期待！</p>', unsafe_allow_html=True)
        st.markdown('</div>', unsafe_allow_html=True)
    
    st.markdown('</div>', unsafe_allow_html=True)
