import requests
import json
import os
import random
import time
from pathlib import Path

user_agents = [
    'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
]

image_dir = 'movie_covers'
data_file = 'foreign_movies.json'

Path(image_dir).mkdir(parents=True, exist_ok=True)

session = requests.Session()

print("正在加载电影数据...")
with open(data_file, 'r', encoding='utf-8') as f:
    data = json.load(f)

movies = data.get('movies', [])
print(f"共 {len(movies)} 部电影")

success_count = 0
skip_count = 0
fail_count = 0

for i, movie in enumerate(movies):
    movie_id = movie.get('id')
    title = movie.get('title', '未知')
    cover_url = movie.get('cover_url')
    cover_local = movie.get('cover_local')
    
    if cover_local and os.path.exists(cover_local):
        print(f"[{i+1}/{len(movies)}] {title} - 图片已存在，跳过")
        skip_count += 1
        continue
    
    if not cover_url:
        print(f"[{i+1}/{len(movies)}] {title} - 没有封面URL")
        fail_count += 1
        continue
    
    print(f"[{i+1}/{len(movies)}] {title} - 正在下载...")
    
    try:
        headers = {
            'User-Agent': random.choice(user_agents),
            'Accept': 'image/webp,image/apng,image/*,*/*;q=0.8',
            'Accept-Language': 'zh-CN,zh;q=0.9,en;q=0.8',
            'Referer': 'https://movie.douban.com/',
            'Accept-Encoding': 'gzip, deflate, br'
        }
        
        response = session.get(cover_url, headers=headers, timeout=30)
        
        if response.status_code == 200:
            if cover_url.endswith('.webp'):
                ext = 'webp'
            elif cover_url.endswith('.jpg') or cover_url.endswith('.jpeg'):
                ext = 'jpg'
            elif cover_url.endswith('.png'):
                ext = 'png'
            else:
                ext = 'jpg'
            
            filename = f"{movie_id}.{ext}"
            filepath = os.path.join(image_dir, filename)
            
            with open(filepath, 'wb') as f:
                f.write(response.content)
            
            movie['cover_local'] = filepath
            print(f"  ✓ 下载成功: {filename}")
            success_count += 1
        else:
            print(f"  ✗ 下载失败: 状态码 {response.status_code}")
            fail_count += 1
            
    except Exception as e:
        print(f"  ✗ 异常: {str(e)[:50]}")
        fail_count += 1
    
    if (i + 1) % 10 == 0:
        print(f"\n进度: {i+1}/{len(movies)}, 成功: {success_count}, 跳过: {skip_count}, 失败: {fail_count}\n")
    
    time.sleep(random.uniform(0.5, 1.5))

print("\n" + "=" * 70)
print(f"批量下载完成！")
print(f"成功: {success_count}")
print(f"跳过: {skip_count}")
print(f"失败: {fail_count}")
print("=" * 70)

print("\n正在保存更新后的数据...")
with open(data_file, 'w', encoding='utf-8') as f:
    json.dump(data, f, ensure_ascii=False, indent=2)
print(f"数据已保存到: {data_file}")
