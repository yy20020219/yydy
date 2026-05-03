import streamlit as st
import os
from database.models import (
    get_all_videos, toggle_like, is_video_liked, 
    get_comments_by_video, create_comment,
    toggle_follow, is_following, toggle_favorite,
    is_video_favorited, increment_share_count, get_user_by_id,
    create_notification, increment_view_count
)
from utils.auth import get_current_user, is_logged_in
from utils.video_processor import format_count

def render_video_card(video, index):
    user = get_current_user()
    user_id = user['id'] if user else None
    
    st.markdown(f'<div class="video-feed-container" id="video-{index}">', unsafe_allow_html=True)
    
    st.markdown('<div class="video-player-wrapper">', unsafe_allow_html=True)
    
    main_cols = st.columns([6, 1])
    
    with main_cols[0]:
        st.markdown('<div class="video-section">', unsafe_allow_html=True)
        
        if os.path.exists(video['video_path']):
            st.video(video['video_path'], autoplay=(index == st.session_state['current_video_index']))
            increment_view_count(video['id'])
        else:
            st.error("视频文件不存在")
        
        st.markdown('<div class="video-overlay-info">', unsafe_allow_html=True)
        
        user_info_cols = st.columns([1, 4, 1])
        with user_info_cols[0]:
            if video.get('user_avatar') and os.path.exists(video['user_avatar']):
                st.image(video['user_avatar'], width=40)
            else:
                st.markdown('<div class="avatar-placeholder">👤</div>', unsafe_allow_html=True)
        
        with user_info_cols[1]:
            st.markdown(f'<span class="overlay-username">@{video["username"]}</span>', unsafe_allow_html=True)
            if user and user['id'] != video['user_id']:
                following = is_following(user['id'], video['user_id'])
                follow_btn_text = "已关注" if following else "+ 关注"
                follow_btn_type = "secondary" if following else "primary"
                if st.button(follow_btn_text, key=f"follow_{video['id']}", type=follow_btn_type):
                    result = toggle_follow(user['id'], video['user_id'])
                    if result:
                        create_notification(video['user_id'], 'follow', actor_id=user['id'])
                    st.rerun()
        
        st.markdown(f'<p class="overlay-description">{video["description"] or "暂无描述"}</p>', unsafe_allow_html=True)
        
        if video['tags'] and video['tags'] != '[]':
            st.markdown(f'<p class="overlay-tags">🏷️ {video["tags"]}</p>', unsafe_allow_html=True)
        
        st.markdown(f'<p class="overlay-music">🎵 原声 - @{video["username"]}</p>', unsafe_allow_html=True)
        
        st.markdown('</div>', unsafe_allow_html=True)
        st.markdown('</div>', unsafe_allow_html=True)
    
    with main_cols[1]:
        st.markdown('<div class="floating-actions">', unsafe_allow_html=True)
        
        is_liked = is_video_liked(video['id'], user_id) if user_id else False
        like_icon = "❤️" if is_liked else "🤍"
        like_count = format_count(video['likes_count'])
        
        st.markdown(f'<div class="float-action-item">', unsafe_allow_html=True)
        if st.button(like_icon, key=f"like_{video['id']}", use_container_width=True):
            if user_id:
                result = toggle_like(video['id'], user_id)
                if result:
                    create_notification(video['user_id'], 'like', actor_id=user_id, video_id=video['id'])
                st.rerun()
            else:
                st.warning("请先登录")
        st.markdown(f'<span class="float-action-count">{like_count}</span>', unsafe_allow_html=True)
        st.markdown('</div>', unsafe_allow_html=True)
        
        comment_count = format_count(video['comments_count'])
        st.markdown(f'<div class="float-action-item">', unsafe_allow_html=True)
        if st.button("💬", key=f"comment_btn_{video['id']}", use_container_width=True):
            st.session_state['show_comments'] = True
            st.session_state['current_comment_video'] = video
            st.rerun()
        st.markdown(f'<span class="float-action-count">{comment_count}</span>', unsafe_allow_html=True)
        st.markdown('</div>', unsafe_allow_html=True)
        
        share_count = format_count(video['shares_count'])
        st.markdown(f'<div class="float-action-item">', unsafe_allow_html=True)
        if st.button("↗️", key=f"share_{video['id']}", use_container_width=True):
            increment_share_count(video['id'])
            st.success(f"分享链接已复制！视频ID: {video['id']}")
        st.markdown(f'<span class="float-action-count">{share_count}</span>', unsafe_allow_html=True)
        st.markdown('</div>', unsafe_allow_html=True)
        
        is_fav = is_video_favorited(video['id'], user_id) if user_id else False
        fav_icon = "💛" if is_fav else "📁"
        st.markdown(f'<div class="float-action-item">', unsafe_allow_html=True)
        if st.button(fav_icon, key=f"fav_{video['id']}", use_container_width=True):
            if user_id:
                toggle_favorite(video['id'], user_id)
                st.rerun()
            else:
                st.warning("请先登录")
        st.markdown('</div>', unsafe_allow_html=True)
        
        st.markdown('</div>', unsafe_allow_html=True)
    
    st.markdown('</div>', unsafe_allow_html=True)
    st.markdown('</div>', unsafe_allow_html=True)

def render_comments_modal():
    if st.session_state.get('show_comments', False):
        video = st.session_state.get('current_comment_video')
        user = get_current_user()
        
        if video:
            st.markdown('<div class="comments-modal">', unsafe_allow_html=True)
            
            header_cols = st.columns([5, 1])
            with header_cols[0]:
                st.markdown(f'<h3 class="comments-title">💬 评论 ({video["comments_count"]})</h3>', unsafe_allow_html=True)
            with header_cols[1]:
                if st.button("✕", key="close_comments"):
                    st.session_state['show_comments'] = False
                    st.session_state['current_comment_video'] = None
                    st.rerun()
            
            st.markdown('<div class="comments-divider"></div>', unsafe_allow_html=True)
            
            if user:
                st.markdown('<div class="comment-input-section">', unsafe_allow_html=True)
                input_cols = st.columns([4, 1])
                with input_cols[0]:
                    comment_text = st.text_input("写下你的评论...", key="comment_input", label_visibility="collapsed")
                with input_cols[1]:
                    if st.button("发送", type="primary", key="send_comment", use_container_width=True):
                        if comment_text.strip():
                            create_comment(video['id'], user['id'], comment_text.strip())
                            video_author = get_user_by_id(video['user_id'])
                            if video_author and video_author['id'] != user['id']:
                                create_notification(
                                    video_author['id'], 'comment', 
                                    actor_id=user['id'], video_id=video['id']
                                )
                            st.session_state['show_comments'] = False
                            st.session_state['current_comment_video'] = None
                            st.rerun()
                        else:
                            st.warning("请输入评论内容")
                st.markdown('</div>', unsafe_allow_html=True)
            
            comments = get_comments_by_video(video['id'], limit=50)
            
            if comments:
                st.markdown('<div class="comments-list">', unsafe_allow_html=True)
                for comment in comments:
                    st.markdown('<div class="comment-item">', unsafe_allow_html=True)
                    
                    comment_cols = st.columns([1, 5])
                    with comment_cols[0]:
                        if comment.get('user_avatar') and os.path.exists(comment['user_avatar']):
                            st.image(comment['user_avatar'], width=35)
                        else:
                            st.markdown('<div class="avatar-placeholder-small">👤</div>', unsafe_allow_html=True)
                    
                    with comment_cols[1]:
                        st.markdown(f'<span class="comment-username">@{comment["username"]}</span>', unsafe_allow_html=True)
                        st.markdown(f'<p class="comment-content">{comment["content"]}</p>', unsafe_allow_html=True)
                        st.markdown(f'<span class="comment-time">{comment["created_at"][:10]}</span>', unsafe_allow_html=True)
                    
                    st.markdown('</div>', unsafe_allow_html=True)
                st.markdown('</div>', unsafe_allow_html=True)
            else:
                st.markdown('<p class="no-comments">暂无评论，快来抢沙发吧！</p>', unsafe_allow_html=True)
            
            st.markdown('</div>', unsafe_allow_html=True)

def render_feed():
    st.markdown('<div class="feed-container">', unsafe_allow_html=True)
    
    videos = get_all_videos(limit=20)
    
    if not videos:
        st.markdown('<div class="empty-feed">', unsafe_allow_html=True)
        st.markdown('<h2>🎬 还没有视频</h2>', unsafe_allow_html=True)
        st.markdown('<p>成为第一个上传视频的人吧！</p>', unsafe_allow_html=True)
        if st.button("➕ 上传视频", type="primary"):
            st.session_state['current_page'] = 'upload'
            st.rerun()
        st.markdown('</div>', unsafe_allow_html=True)
    else:
        current_index = st.session_state.get('current_video_index', 0)
        
        if current_index >= len(videos):
            current_index = 0
            st.session_state['current_video_index'] = 0
        
        st.markdown('<div class="navigation-buttons">', unsafe_allow_html=True)
        nav_cols = st.columns([1, 2, 1])
        
        with nav_cols[0]:
            if current_index > 0:
                if st.button("⬆️ 上一个", key="prev_video", use_container_width=True):
                    st.session_state['current_video_index'] = current_index - 1
                    st.rerun()
        
        with nav_cols[1]:
            st.markdown(f'<div class="video-counter">视频 {current_index + 1} / {len(videos)}</div>', unsafe_allow_html=True)
        
        with nav_cols[2]:
            if current_index < len(videos) - 1:
                if st.button("⬇️ 下一个", key="next_video", type="primary", use_container_width=True):
                    st.session_state['current_video_index'] = current_index + 1
                    st.rerun()
        
        st.markdown('</div>', unsafe_allow_html=True)
        
        current_video = videos[current_index]
        render_video_card(current_video, current_index)
    
    st.markdown('</div>', unsafe_allow_html=True)
    
    render_comments_modal()
