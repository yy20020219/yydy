import os
from PIL import Image
import streamlit as st
from datetime import datetime

try:
    import cv2
    CV2_AVAILABLE = True
except ImportError:
    CV2_AVAILABLE = False
    st.warning("OpenCV 未安装，视频缩略图生成功能将不可用。")

UPLOADS_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'uploads')
VIDEOS_DIR = os.path.join(UPLOADS_DIR, 'videos')
THUMBNAILS_DIR = os.path.join(UPLOADS_DIR, 'thumbnails')
AVATARS_DIR = os.path.join(UPLOADS_DIR, 'avatars')

def ensure_dirs():
    for dir_path in [UPLOADS_DIR, VIDEOS_DIR, THUMBNAILS_DIR, AVATARS_DIR]:
        if not os.path.exists(dir_path):
            os.makedirs(dir_path)

def generate_thumbnail(video_path, output_path=None, time_seconds=1):
    if not CV2_AVAILABLE:
        st.warning("OpenCV 未安装，无法生成缩略图")
        return None
    
    try:
        if output_path is None:
            base_name = os.path.splitext(os.path.basename(video_path))[0]
            output_path = os.path.join(THUMBNAILS_DIR, f'{base_name}_thumb.jpg')
        
        cap = cv2.VideoCapture(video_path)
        if not cap.isOpened():
            return None
        
        fps = cap.get(cv2.CAP_PROP_FPS)
        frame_number = int(fps * time_seconds)
        cap.set(cv2.CAP_PROP_POS_FRAMES, frame_number)
        
        ret, frame = cap.read()
        if ret:
            frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            img = Image.fromarray(frame_rgb)
            
            max_size = (480, 854)
            img.thumbnail(max_size, Image.Resampling.LANCZOS)
            img.save(output_path, 'JPEG', quality=85)
            cap.release()
            return output_path
        else:
            cap.release()
            return None
    except Exception as e:
        st.error(f"生成缩略图失败: {e}")
        return None

def save_uploaded_video(uploaded_file):
    ensure_dirs()
    
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    original_name = os.path.splitext(uploaded_file.name)[0]
    extension = os.path.splitext(uploaded_file.name)[1] or '.mp4'
    
    safe_name = "".join([c if c.isalnum() else "_" for c in original_name])
    video_filename = f'{timestamp}_{safe_name}{extension}'
    video_path = os.path.join(VIDEOS_DIR, video_filename)
    
    with open(video_path, 'wb') as f:
        f.write(uploaded_file.getbuffer())
    
    return video_path

def save_uploaded_avatar(uploaded_file):
    ensure_dirs()
    
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    original_name = os.path.splitext(uploaded_file.name)[0]
    extension = os.path.splitext(uploaded_file.name)[1] or '.jpg'
    
    safe_name = "".join([c if c.isalnum() else "_" for c in original_name])
    avatar_filename = f'{timestamp}_{safe_name}{extension}'
    avatar_path = os.path.join(AVATARS_DIR, avatar_filename)
    
    try:
        img = Image.open(uploaded_file)
        max_size = (200, 200)
        img.thumbnail(max_size, Image.Resampling.LANCZOS)
        img.save(avatar_path, 'JPEG', quality=85)
        return avatar_path
    except Exception as e:
        st.error(f"保存头像失败: {e}")
        return None

def get_relative_path(full_path):
    project_root = os.path.dirname(os.path.dirname(__file__))
    return os.path.relpath(full_path, project_root)

def format_count(count):
    if count >= 1000000:
        return f'{count / 1000000:.1f}M'
    elif count >= 1000:
        return f'{count / 1000:.1f}K'
    else:
        return str(count)
