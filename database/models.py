import sqlite3
import os
from datetime import datetime
from contextlib import contextmanager

DB_PATH = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'kikkok.db')

@contextmanager
def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    try:
        yield conn
    finally:
        conn.close()

def init_db():
    with get_db() as conn:
        cursor = conn.cursor()
        
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT UNIQUE NOT NULL,
                password TEXT NOT NULL,
                avatar TEXT DEFAULT '',
                bio TEXT DEFAULT '',
                created_at TEXT NOT NULL
            )
        ''')
        
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS videos (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                title TEXT DEFAULT '',
                description TEXT DEFAULT '',
                video_path TEXT NOT NULL,
                thumbnail_path TEXT DEFAULT '',
                likes_count INTEGER DEFAULT 0,
                comments_count INTEGER DEFAULT 0,
                shares_count INTEGER DEFAULT 0,
                views_count INTEGER DEFAULT 0,
                tags TEXT DEFAULT '[]',
                created_at TEXT NOT NULL,
                FOREIGN KEY (user_id) REFERENCES users (id)
            )
        ''')
        
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS comments (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                video_id INTEGER NOT NULL,
                user_id INTEGER NOT NULL,
                content TEXT NOT NULL,
                likes_count INTEGER DEFAULT 0,
                created_at TEXT NOT NULL,
                FOREIGN KEY (video_id) REFERENCES videos (id),
                FOREIGN KEY (user_id) REFERENCES users (id)
            )
        ''')
        
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS likes (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                video_id INTEGER NOT NULL,
                user_id INTEGER NOT NULL,
                created_at TEXT NOT NULL,
                UNIQUE(video_id, user_id),
                FOREIGN KEY (video_id) REFERENCES videos (id),
                FOREIGN KEY (user_id) REFERENCES users (id)
            )
        ''')
        
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS follows (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                follower_id INTEGER NOT NULL,
                following_id INTEGER NOT NULL,
                created_at TEXT NOT NULL,
                UNIQUE(follower_id, following_id),
                FOREIGN KEY (follower_id) REFERENCES users (id),
                FOREIGN KEY (following_id) REFERENCES users (id)
            )
        ''')
        
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS favorites (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                video_id INTEGER NOT NULL,
                user_id INTEGER NOT NULL,
                created_at TEXT NOT NULL,
                UNIQUE(video_id, user_id),
                FOREIGN KEY (video_id) REFERENCES videos (id),
                FOREIGN KEY (user_id) REFERENCES users (id)
            )
        ''')
        
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS notifications (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                type TEXT NOT NULL,
                actor_id INTEGER,
                video_id INTEGER,
                comment_id INTEGER,
                read INTEGER DEFAULT 0,
                created_at TEXT NOT NULL,
                FOREIGN KEY (user_id) REFERENCES users (id),
                FOREIGN KEY (actor_id) REFERENCES users (id),
                FOREIGN KEY (video_id) REFERENCES videos (id),
                FOREIGN KEY (comment_id) REFERENCES comments (id)
            )
        ''')
        
        conn.commit()
        print("数据库初始化完成")

def get_user_by_username(username):
    with get_db() as conn:
        cursor = conn.cursor()
        cursor.execute('SELECT * FROM users WHERE username = ?', (username,))
        user = cursor.fetchone()
        return dict(user) if user else None

def get_user_by_id(user_id):
    with get_db() as conn:
        cursor = conn.cursor()
        cursor.execute('SELECT * FROM users WHERE id = ?', (user_id,))
        user = cursor.fetchone()
        return dict(user) if user else None

def create_user(username, password, avatar='', bio=''):
    with get_db() as conn:
        cursor = conn.cursor()
        try:
            created_at = datetime.now().isoformat()
            cursor.execute(
                'INSERT INTO users (username, password, avatar, bio, created_at) VALUES (?, ?, ?, ?, ?)',
                (username, password, avatar, bio, created_at)
            )
            conn.commit()
            return cursor.lastrowid
        except sqlite3.IntegrityError:
            return None

def get_all_videos(limit=50):
    with get_db() as conn:
        cursor = conn.cursor()
        cursor.execute('''
            SELECT v.*, u.username, u.avatar as user_avatar 
            FROM videos v 
            JOIN users u ON v.user_id = u.id 
            ORDER BY v.created_at DESC 
            LIMIT ?
        ''', (limit,))
        videos = cursor.fetchall()
        return [dict(video) for video in videos]

def get_video_by_id(video_id):
    with get_db() as conn:
        cursor = conn.cursor()
        cursor.execute('''
            SELECT v.*, u.username, u.avatar as user_avatar 
            FROM videos v 
            JOIN users u ON v.user_id = u.id 
            WHERE v.id = ?
        ''', (video_id,))
        video = cursor.fetchone()
        return dict(video) if video else None

def create_video(user_id, title, description, video_path, thumbnail_path='', tags='[]'):
    with get_db() as conn:
        cursor = conn.cursor()
        created_at = datetime.now().isoformat()
        cursor.execute(
            '''INSERT INTO videos 
               (user_id, title, description, video_path, thumbnail_path, tags, created_at) 
               VALUES (?, ?, ?, ?, ?, ?, ?)''',
            (user_id, title, description, video_path, thumbnail_path, tags, created_at)
        )
        conn.commit()
        return cursor.lastrowid

def get_comments_by_video(video_id, limit=50):
    with get_db() as conn:
        cursor = conn.cursor()
        cursor.execute('''
            SELECT c.*, u.username, u.avatar as user_avatar 
            FROM comments c 
            JOIN users u ON c.user_id = u.id 
            WHERE c.video_id = ? 
            ORDER BY c.created_at DESC 
            LIMIT ?
        ''', (video_id, limit))
        comments = cursor.fetchall()
        return [dict(comment) for comment in comments]

def create_comment(video_id, user_id, content):
    with get_db() as conn:
        cursor = conn.cursor()
        created_at = datetime.now().isoformat()
        cursor.execute(
            'INSERT INTO comments (video_id, user_id, content, created_at) VALUES (?, ?, ?, ?)',
            (video_id, user_id, content, created_at)
        )
        cursor.execute(
            'UPDATE videos SET comments_count = comments_count + 1 WHERE id = ?',
            (video_id,)
        )
        conn.commit()
        return cursor.lastrowid

def toggle_like(video_id, user_id):
    with get_db() as conn:
        cursor = conn.cursor()
        cursor.execute(
            'SELECT * FROM likes WHERE video_id = ? AND user_id = ?',
            (video_id, user_id)
        )
        existing = cursor.fetchone()
        
        if existing:
            cursor.execute(
                'DELETE FROM likes WHERE video_id = ? AND user_id = ?',
                (video_id, user_id)
            )
            cursor.execute(
                'UPDATE videos SET likes_count = likes_count - 1 WHERE id = ?',
                (video_id,)
            )
            conn.commit()
            return False
        else:
            created_at = datetime.now().isoformat()
            cursor.execute(
                'INSERT INTO likes (video_id, user_id, created_at) VALUES (?, ?, ?)',
                (video_id, user_id, created_at)
            )
            cursor.execute(
                'UPDATE videos SET likes_count = likes_count + 1 WHERE id = ?',
                (video_id,)
            )
            conn.commit()
            return True

def is_video_liked(video_id, user_id):
    with get_db() as conn:
        cursor = conn.cursor()
        cursor.execute(
            'SELECT * FROM likes WHERE video_id = ? AND user_id = ?',
            (video_id, user_id)
        )
        return cursor.fetchone() is not None

def toggle_follow(follower_id, following_id):
    if follower_id == following_id:
        return False
    
    with get_db() as conn:
        cursor = conn.cursor()
        cursor.execute(
            'SELECT * FROM follows WHERE follower_id = ? AND following_id = ?',
            (follower_id, following_id)
        )
        existing = cursor.fetchone()
        
        if existing:
            cursor.execute(
                'DELETE FROM follows WHERE follower_id = ? AND following_id = ?',
                (follower_id, following_id)
            )
            conn.commit()
            return False
        else:
            created_at = datetime.now().isoformat()
            cursor.execute(
                'INSERT INTO follows (follower_id, following_id, created_at) VALUES (?, ?, ?)',
                (follower_id, following_id, created_at)
            )
            conn.commit()
            return True

def is_following(follower_id, following_id):
    with get_db() as conn:
        cursor = conn.cursor()
        cursor.execute(
            'SELECT * FROM follows WHERE follower_id = ? AND following_id = ?',
            (follower_id, following_id)
        )
        return cursor.fetchone() is not None

def get_followers_count(user_id):
    with get_db() as conn:
        cursor = conn.cursor()
        cursor.execute(
            'SELECT COUNT(*) FROM follows WHERE following_id = ?',
            (user_id,)
        )
        return cursor.fetchone()[0]

def get_following_count(user_id):
    with get_db() as conn:
        cursor = conn.cursor()
        cursor.execute(
            'SELECT COUNT(*) FROM follows WHERE follower_id = ?',
            (user_id,)
        )
        return cursor.fetchone()[0]

def toggle_favorite(video_id, user_id):
    with get_db() as conn:
        cursor = conn.cursor()
        cursor.execute(
            'SELECT * FROM favorites WHERE video_id = ? AND user_id = ?',
            (video_id, user_id)
        )
        existing = cursor.fetchone()
        
        if existing:
            cursor.execute(
                'DELETE FROM favorites WHERE video_id = ? AND user_id = ?',
                (video_id, user_id)
            )
            conn.commit()
            return False
        else:
            created_at = datetime.now().isoformat()
            cursor.execute(
                'INSERT INTO favorites (video_id, user_id, created_at) VALUES (?, ?, ?)',
                (video_id, user_id, created_at)
            )
            conn.commit()
            return True

def is_video_favorited(video_id, user_id):
    with get_db() as conn:
        cursor = conn.cursor()
        cursor.execute(
            'SELECT * FROM favorites WHERE video_id = ? AND user_id = ?',
            (video_id, user_id)
        )
        return cursor.fetchone() is not None

def get_user_videos(user_id):
    with get_db() as conn:
        cursor = conn.cursor()
        cursor.execute('''
            SELECT v.*, u.username, u.avatar as user_avatar 
            FROM videos v 
            JOIN users u ON v.user_id = u.id 
            WHERE v.user_id = ? 
            ORDER BY v.created_at DESC
        ''', (user_id,))
        videos = cursor.fetchall()
        return [dict(video) for video in videos]

def get_user_favorites(user_id):
    with get_db() as conn:
        cursor = conn.cursor()
        cursor.execute('''
            SELECT v.*, u.username, u.avatar as user_avatar 
            FROM videos v 
            JOIN users u ON v.user_id = u.id 
            JOIN favorites f ON v.id = f.video_id 
            WHERE f.user_id = ? 
            ORDER BY f.created_at DESC
        ''', (user_id,))
        videos = cursor.fetchall()
        return [dict(video) for video in videos]

def search_videos(query):
    with get_db() as conn:
        cursor = conn.cursor()
        search_pattern = f'%{query}%'
        cursor.execute('''
            SELECT v.*, u.username, u.avatar as user_avatar 
            FROM videos v 
            JOIN users u ON v.user_id = u.id 
            WHERE v.title LIKE ? OR v.description LIKE ? OR v.tags LIKE ? OR u.username LIKE ?
            ORDER BY v.created_at DESC
            LIMIT 50
        ''', (search_pattern, search_pattern, search_pattern, search_pattern))
        videos = cursor.fetchall()
        return [dict(video) for video in videos]

def increment_share_count(video_id):
    with get_db() as conn:
        cursor = conn.cursor()
        cursor.execute(
            'UPDATE videos SET shares_count = shares_count + 1 WHERE id = ?',
            (video_id,)
        )
        conn.commit()

def increment_view_count(video_id):
    with get_db() as conn:
        cursor = conn.cursor()
        cursor.execute(
            'UPDATE videos SET views_count = views_count + 1 WHERE id = ?',
            (video_id,)
        )
        conn.commit()

def get_unread_notifications_count(user_id):
    with get_db() as conn:
        cursor = conn.cursor()
        cursor.execute(
            'SELECT COUNT(*) FROM notifications WHERE user_id = ? AND read = 0',
            (user_id,)
        )
        return cursor.fetchone()[0]

def get_notifications(user_id, limit=50):
    with get_db() as conn:
        cursor = conn.cursor()
        cursor.execute('''
            SELECT n.*, u.username as actor_username, u.avatar as actor_avatar
            FROM notifications n
            LEFT JOIN users u ON n.actor_id = u.id
            WHERE n.user_id = ?
            ORDER BY n.created_at DESC
            LIMIT ?
        ''', (user_id, limit))
        notifications = cursor.fetchall()
        return [dict(notif) for notif in notifications]

def mark_notification_read(notification_id):
    with get_db() as conn:
        cursor = conn.cursor()
        cursor.execute(
            'UPDATE notifications SET read = 1 WHERE id = ?',
            (notification_id,)
        )
        conn.commit()

def create_notification(user_id, notification_type, actor_id=None, video_id=None, comment_id=None):
    with get_db() as conn:
        cursor = conn.cursor()
        created_at = datetime.now().isoformat()
        cursor.execute(
            '''INSERT INTO notifications 
               (user_id, type, actor_id, video_id, comment_id, created_at) 
               VALUES (?, ?, ?, ?, ?, ?)''',
            (user_id, notification_type, actor_id, video_id, comment_id, created_at)
        )
        conn.commit()
        return cursor.lastrowid
