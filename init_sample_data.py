import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from database.models import init_db, create_user, create_video, create_comment, toggle_like, toggle_follow
from utils.auth import hash_password

UPLOADS_DIR = os.path.join(os.path.dirname(__file__), 'uploads')
VIDEOS_DIR = os.path.join(UPLOADS_DIR, 'videos')

def ensure_dirs():
    for dir_path in [UPLOADS_DIR, VIDEOS_DIR]:
        if not os.path.exists(dir_path):
            os.makedirs(dir_path)

SAMPLE_VIDEOS_DIR = os.path.join(os.path.dirname(__file__), 'sample_videos')

def create_sample_users():
    users_data = [
        {
            'username': 'travel_lover',
            'password': 'password123',
            'bio': '热爱旅行，分享世界各地的美景 ✈️🌍',
            'avatar': ''
        },
        {
            'username': 'foodie_wang',
            'password': 'password123',
            'bio': '美食探索者，带你发现城市里的隐藏美味 🍜😋',
            'avatar': ''
        },
        {
            'username': 'dance_studio',
            'password': 'password123',
            'bio': '专业舞蹈教学，每天更新精彩舞蹈视频 💃🎵',
            'avatar': ''
        },
        {
            'username': 'pet_friends',
            'password': 'password123',
            'bio': '记录宠物日常，治愈你的每一天 🐱🐕',
            'avatar': ''
        },
        {
            'username': 'tech_geek',
            'password': 'password123',
            'bio': '科技数码爱好者，分享有趣的科技知识 💻🔧',
            'avatar': ''
        }
    ]
    
    user_ids = []
    for user_data in users_data:
        hashed_password = hash_password(user_data['password'])
        user_id = create_user(
            username=user_data['username'],
            password=hashed_password,
            avatar=user_data['avatar'],
            bio=user_data['bio']
        )
        if user_id:
            user_ids.append(user_id)
            print(f"创建用户: {user_data['username']} (ID: {user_id})")
    
    return user_ids

def create_sample_videos(user_ids):
    if not user_ids:
        print("没有用户，无法创建视频")
        return []
    
    ensure_dirs()
    
    sample_videos = []
    
    if os.path.exists(SAMPLE_VIDEOS_DIR):
        video_files = [f for f in os.listdir(SAMPLE_VIDEOS_DIR) if f.endswith(('.mp4', '.mov', '.avi'))]
        
        for i, video_file in enumerate(video_files[:10]):
            video_path = os.path.join(SAMPLE_VIDEOS_DIR, video_file)
            user_index = i % len(user_ids)
            user_id = user_ids[user_index]
            
            sample_videos.append({
                'user_id': user_id,
                'video_path': video_path,
                'title': '',
                'description': '',
                'tags': '[]'
            })
    
    if not sample_videos:
        print("警告：没有找到示例视频文件")
        print("请在 sample_videos 目录下放置一些视频文件，或者通过应用上传视频")
        
        sample_videos = [
            {
                'user_id': user_ids[0],
                'video_path': 'uploads/videos/placeholder.mp4',
                'title': '东京街头的夜景',
                'description': '夜晚的东京塔真的太美了！这是我第一次来日本，被这里的夜景深深震撼。涩谷十字路口人来人往，感受到了这座城市的活力。#东京 #旅行 #夜景',
                'tags': '["东京", "旅行", "夜景"]'
            },
            {
                'user_id': user_ids[1],
                'video_path': 'uploads/videos/placeholder.mp4',
                'title': '正宗四川火锅',
                'description': '终于吃到了心心念念的四川火锅！麻辣鲜香，真的太好吃了。推荐他们家的毛肚和鸭肠，绝对是必点！配上冰可乐，绝了！#美食 #火锅 #四川',
                'tags': '["美食", "火锅", "四川"]'
            },
            {
                'user_id': user_ids[2],
                'video_path': 'uploads/videos/placeholder.mp4',
                'title': '热门舞蹈教学',
                'description': '今天教大家最近超火的舞蹈！动作分解详细，零基础也能学会。跟着音乐动起来，一起变美变自信！记得点赞收藏，关注我看更多舞蹈教学~ #舞蹈 #教学 #热门',
                'tags': '["舞蹈", "教学", "热门"]'
            },
            {
                'user_id': user_ids[3],
                'video_path': 'uploads/videos/placeholder.mp4',
                'title': '我家猫咪的日常',
                'description': '看看我家小橘猫今天又在做什么？每天就是吃了睡睡了吃，过得比我还舒服~不过真的好可爱，每天看着它心情都变好了！#猫咪 #宠物 #萌宠',
                'tags': '["猫咪", "宠物", "萌宠"]'
            },
            {
                'user_id': user_ids[4],
                'video_path': 'uploads/videos/placeholder.mp4',
                'title': '新手机开箱体验',
                'description': '刚拿到最新款手机，来个开箱视频！包装真的很精美，开机速度超快。相机效果也很惊艳，夜景模式特别好用。详细评测稍后奉上，记得关注哦！#科技 #数码 #开箱',
                'tags': '["科技", "数码", "开箱"]'
            }
        ]
    
    video_ids = []
    for video_data in sample_videos:
        try:
            video_id = create_video(
                user_id=video_data['user_id'],
                title=video_data.get('title', ''),
                description=video_data.get('description', ''),
                video_path=video_data['video_path'],
                thumbnail_path='',
                tags=video_data.get('tags', '[]')
            )
            if video_id:
                video_ids.append(video_id)
                print(f"创建视频: ID {video_id} (用户ID: {video_data['user_id']})")
        except Exception as e:
            print(f"创建视频失败: {e}")
    
    return video_ids

def create_sample_interactions(user_ids, video_ids):
    if not user_ids or not video_ids:
        return
    
    print("\n创建示例互动数据...")
    
    for i, video_id in enumerate(video_ids):
        for j, user_id in enumerate(user_ids):
            if (i + j) % 3 == 0:
                toggle_like(video_id, user_id)
                print(f"用户 {user_id} 点赞了视频 {video_id}")
    
    comments_data = [
        "太好看了！👍",
        "请问这是在哪里拍的呀？",
        "学到了，感谢分享！",
        "好可爱啊🥰",
        "这也太厉害了吧！",
        "收藏了，下次试试",
        "背景音乐是什么呀？好好听",
        "羡慕了羡慕了",
        "请问用的什么设备拍的？",
        "期待更新！"
    ]
    
    for i, video_id in enumerate(video_ids[:3]):
        for j, user_id in enumerate(user_ids):
            if (i + j) % 2 == 0:
                comment_index = (i * 3 + j) % len(comments_data)
                create_comment(video_id, user_id, comments_data[comment_index])
                print(f"用户 {user_id} 评论了视频 {video_id}")
    
    for i in range(1, len(user_ids)):
        toggle_follow(user_ids[i], user_ids[0])
        print(f"用户 {user_ids[i]} 关注了用户 {user_ids[0]}")

def main():
    print("=" * 50)
    print("Kikkok 示例数据初始化")
    print("=" * 50)
    
    print("\n初始化数据库...")
    init_db()
    
    print("\n创建示例用户...")
    user_ids = create_sample_users()
    
    print("\n创建示例视频...")
    video_ids = create_sample_videos(user_ids)
    
    if user_ids and video_ids:
        create_sample_interactions(user_ids, video_ids)
    
    print("\n" + "=" * 50)
    print("示例数据初始化完成！")
    print("=" * 50)
    print("\n默认用户账号：")
    print("  - 用户名: travel_lover, 密码: password123")
    print("  - 用户名: foodie_wang, 密码: password123")
    print("  - 用户名: dance_studio, 密码: password123")
    print("  - 用户名: pet_friends, 密码: password123")
    print("  - 用户名: tech_geek, 密码: password123")
    print("\n提示：")
    print("  - 如果有真实视频文件，请放在 sample_videos 目录下")
    print("  - 运行 'streamlit run app.py' 启动应用")
    print("  - 或者自己注册新账号上传视频")

if __name__ == "__main__":
    main()
