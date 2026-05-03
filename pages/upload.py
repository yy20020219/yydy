import streamlit as st
import os
from database.models import create_video
from utils.auth import get_current_user, require_login
from utils.video_processor import (
    save_uploaded_video, generate_thumbnail, ensure_dirs
)

def render_upload():
    require_login()
    user = get_current_user()
    
    ensure_dirs()
    
    st.markdown('<div class="upload-container">', unsafe_allow_html=True)
    
    st.markdown('<h1 class="page-title">➕ 上传视频</h1>', unsafe_allow_html=True)
    
    upload_cols = st.columns([1, 1])
    
    with upload_cols[0]:
        st.markdown('<div class="upload-section">', unsafe_allow_html=True)
        
        uploaded_file = st.file_uploader(
            "选择视频文件",
            type=['mp4', 'mov', 'avi', 'mkv'],
            key="video_upload",
            help="支持 MP4, MOV, AVI, MKV 格式"
        )
        
        if uploaded_file is not None:
            st.success(f"已选择: {uploaded_file.name}")
            
            st.markdown('<div class="upload-preview">', unsafe_allow_html=True)
            st.video(uploaded_file)
            st.markdown('</div>', unsafe_allow_html=True)
        
        st.markdown('</div>', unsafe_allow_html=True)
    
    with upload_cols[1]:
        st.markdown('<div class="upload-form">', unsafe_allow_html=True)
        
        st.markdown('<h3>视频信息</h3>', unsafe_allow_html=True)
        
        title = st.text_input("视频标题", placeholder="给你的视频起个吸引人的标题", max_chars=100)
        
        description = st.text_area("视频描述", placeholder="描述一下这个视频...", max_chars=500, height=100)
        
        tags_input = st.text_input("标签", placeholder="用逗号分隔，如: 美食,旅行,vlog")
        
        st.markdown('<h4>分类</h4>', unsafe_allow_html=True)
        category_cols = st.columns(3)
        categories = ["舞蹈", "音乐", "美食", "旅行", "搞笑", "知识"]
        selected_categories = []
        
        for i, cat in enumerate(categories):
            with category_cols[i % 3]:
                if st.checkbox(cat, key=f"cat_check_{cat}"):
                    selected_categories.append(cat)
        
        st.markdown('<div class="upload-divider"></div>', unsafe_allow_html=True)
        
        if uploaded_file is not None:
            progress_bar = st.progress(0)
            status_text = st.empty()
            
            if st.button("🚀 发布视频", type="primary", use_container_width=True):
                if not title:
                    st.error("请输入视频标题")
                else:
                    try:
                        status_text.text("正在保存视频...")
                        progress_bar.progress(20)
                        
                        video_path = save_uploaded_video(uploaded_file)
                        
                        status_text.text("正在生成缩略图...")
                        progress_bar.progress(50)
                        
                        thumbnail_path = generate_thumbnail(video_path)
                        
                        status_text.text("正在保存到数据库...")
                        progress_bar.progress(80)
                        
                        tags_list = []
                        if tags_input:
                            tags_list = [tag.strip() for tag in tags_input.split(',') if tag.strip()]
                        tags_list.extend(selected_categories)
                        
                        import json
                        tags_json = json.dumps(tags_list, ensure_ascii=False)
                        
                        video_id = create_video(
                            user_id=user['id'],
                            title=title,
                            description=description,
                            video_path=video_path,
                            thumbnail_path=thumbnail_path or '',
                            tags=tags_json
                        )
                        
                        progress_bar.progress(100)
                        status_text.text("")
                        
                        st.success(f"视频发布成功！视频ID: {video_id}")
                        
                        st.balloons()
                        
                        st.session_state['current_page'] = 'home'
                        st.rerun()
                        
                    except Exception as e:
                        st.error(f"上传失败: {e}")
                        status_text.text("")
        else:
            st.info("请先选择要上传的视频文件")
            
            st.button("🚀 发布视频", type="primary", use_container_width=True, disabled=True)
        
        st.markdown('</div>', unsafe_allow_html=True)
    
    st.markdown('<div class="upload-tips">', unsafe_allow_html=True)
    st.markdown('''
    <h3>💡 上传小贴士</h3>
    <ul>
        <li>视频时长建议 15秒-5分钟</li>
        <li>竖屏视频 (9:16) 体验更佳</li>
        <li>添加热门标签可以获得更多曝光</li>
        <li>清晰的封面图吸引更多点击</li>
    </ul>
    ''', unsafe_allow_html=True)
    st.markdown('</div>', unsafe_allow_html=True)
    
    st.markdown('</div>', unsafe_allow_html=True)
