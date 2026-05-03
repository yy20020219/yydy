import streamlit as st
import os
from database.models import get_all_videos, search_videos, get_video_by_id
from utils.auth import get_current_user
from utils.video_processor import format_count

def render_video_thumbnail(video, on_click_callback=None):
    st.markdown('<div class="discover-thumbnail">', unsafe_allow_html=True)
    
    if video.get('thumbnail_path') and os.path.exists(video['thumbnail_path']):
        st.image(video['thumbnail_path'], use_container_width=True)
    elif os.path.exists(video['video_path']):
        st.video(video['video_path'], start_time=1)
    else:
        st.markdown('<div class="thumbnail-placeholder">🎬</div>', unsafe_allow_html=True)
    
    st.markdown(f'<div class="thumbnail-overlay">', unsafe_allow_html=True)
    st.markdown(f'<span class="thumbnail-stats">❤️ {format_count(video["likes_count"])}</span>', unsafe_allow_html=True)
    st.markdown('</div>', unsafe_allow_html=True)
    
    st.markdown('</div>', unsafe_allow_html=True)

def render_discover():
    st.markdown('<div class="discover-container">', unsafe_allow_html=True)
    
    st.markdown('<h1 class="page-title">🔍 发现</h1>', unsafe_allow_html=True)
    
    search_cols = st.columns([4, 1])
    with search_cols[0]:
        search_query = st.text_input(
            "搜索", 
            placeholder="搜索视频、用户、标签...",
            label_visibility="collapsed",
            key="discover_search"
        )
    with search_cols[1]:
        search_button = st.button("🔍 搜索", type="primary", use_container_width=True)
    
    st.markdown('<div class="category-tags">', unsafe_allow_html=True)
    cat_cols = st.columns(6)
    categories = ["全部", "舞蹈", "音乐", "美食", "旅行", "搞笑"]
    for i, cat in enumerate(categories):
        with cat_cols[i]:
            if st.button(cat, key=f"cat_{cat}", use_container_width=True):
                st.session_state['selected_category'] = cat
    st.markdown('</div>', unsafe_allow_html=True)
    
    if search_query or search_button:
        videos = search_videos(search_query)
        st.markdown(f'<p class="search-result">搜索 "{search_query}" 找到了 {len(videos)} 个视频</p>', unsafe_allow_html=True)
    else:
        videos = get_all_videos(limit=50)
    
    if not videos:
        st.markdown('<div class="empty-discover">', unsafe_allow_html=True)
        st.markdown('<h2>🔍 没有找到视频</h2>', unsafe_allow_html=True)
        st.markdown('<p>试试其他关键词吧</p>', unsafe_allow_html=True)
        st.markdown('</div>', unsafe_allow_html=True)
    else:
        st.markdown('<div class="video-grid">', unsafe_allow_html=True)
        
        cols_per_row = 3
        rows = [videos[i:i + cols_per_row] for i in range(0, len(videos), cols_per_row)]
        
        for row_idx, row in enumerate(rows):
            cols = st.columns(cols_per_row)
            for col_idx, video in enumerate(row):
                with cols[col_idx]:
                    render_video_thumbnail(video)
                    
                    if st.button(f"@{video['username']}", key=f"watch_{video['id']}", use_container_width=True):
                        st.session_state['selected_video'] = video['id']
                        st.session_state['current_page'] = 'home'
                        st.rerun()
        
        st.markdown('</div>', unsafe_allow_html=True)
    
    st.markdown('<h2 class="section-title">🔥 热门话题</h2>', unsafe_allow_html=True)
    
    st.markdown('<div class="trending-topics">', unsafe_allow_html=True)
    trend_cols = st.columns(3)
    
    trending_topics = [
        {"tag": "#夏日穿搭", "count": "12.5M"},
        {"tag": "#美食分享", "count": "8.2M"},
        {"tag": "#旅行日记", "count": "6.7M"},
        {"tag": "#健身打卡", "count": "5.1M"},
        {"tag": "#宠物日常", "count": "4.8M"},
        {"tag": "#知识分享", "count": "3.9M"},
    ]
    
    for i, topic in enumerate(trending_topics):
        col = trend_cols[i % 3]
        with col:
            st.markdown(f'''
            <div class="topic-card">
                <div class="topic-icon">#️⃣</div>
                <div class="topic-info">
                    <span class="topic-tag">{topic["tag"]}</span>
                    <span class="topic-count">{topic["count"]} 播放</span>
                </div>
            </div>
            ''', unsafe_allow_html=True)
    
    st.markdown('</div>', unsafe_allow_html=True)
    
    st.markdown('</div>', unsafe_allow_html=True)
