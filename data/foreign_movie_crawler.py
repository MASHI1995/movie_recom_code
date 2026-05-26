import requests
import json
import time
import random
import os
from pathlib import Path
import re

class ForeignMovieCrawler:
    def __init__(self, target_count=1000):
        self.user_agents = [
            'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
            'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/16.6 Safari/605.1.15',
            'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
        ]
        
        self.max_movies = target_count
        self.image_dir = 'foreign_movie_covers'
        self.data_file = 'foreign_movies.json'
        self.cache_file = 'foreign_crawled_cache.json'
        
        self.movies = []
        self.crawled_ids = set()
        self.session = requests.Session()
        
        self.init_directories()
        self.load_cache()
        self.load_existing_data()
    
    def init_directories(self):
        Path(self.image_dir).mkdir(parents=True, exist_ok=True)
        Path('').mkdir(parents=True, exist_ok=True)
    
    def get_headers(self, referer=None):
        headers = {
            'User-Agent': random.choice(self.user_agents),
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,image/apng,*/*;q=0.8',
            'Accept-Language': 'en-US,en;q=0.9',
            'Connection': 'keep-alive'
        }
        if referer:
            headers['Referer'] = referer
        return headers
    
    def load_cache(self):
        if os.path.exists(self.cache_file):
            try:
                with open(self.cache_file, 'r', encoding='utf-8') as f:
                    cache_data = json.load(f)
                    self.crawled_ids = set(cache_data.get('crawled_ids', []))
                print(f"已加载缓存: {len(self.crawled_ids)} 个已爬取ID")
            except Exception as e:
                print(f"加载缓存失败: {e}")
                self.crawled_ids = set()
    
    def save_cache(self):
        cache_data = {
            'crawled_ids': list(self.crawled_ids),
            'cache_time': time.strftime('%Y-%m-%d %H:%M:%S')
        }
        try:
            with open(self.cache_file, 'w', encoding='utf-8') as f:
                json.dump(cache_data, f, ensure_ascii=False, indent=2)
        except Exception as e:
            print(f"保存缓存失败: {e}")
    
    def load_existing_data(self):
        if os.path.exists(self.data_file):
            try:
                with open(self.data_file, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    self.movies = data.get('movies', [])
                print(f"已加载现有数据: {len(self.movies)} 部电影")
            except Exception as e:
                print(f"加载数据失败: {e}")
                self.movies = []
    
    def save_data(self):
        data = {
            'count': len(self.movies),
            'target_count': self.max_movies,
            'crawl_time': time.strftime('%Y-%m-%d %H:%M:%S'),
            'movies': self.movies
        }
        
        with open(self.data_file, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
    
    def download_image(self, url, movie_id):
        if not url:
            print(f"  封面URL为空，跳过下载")
            return None
        
        try:
            if url.endswith('.webp'):
                ext = 'webp'
            elif url.endswith('.jpg') or url.endswith('.jpeg'):
                ext = 'jpg'
            elif url.endswith('.png'):
                ext = 'png'
            else:
                ext = 'jpg'
            
            filename = f"{movie_id}.{ext}"
            filepath = os.path.join(self.image_dir, filename)
            
            if os.path.exists(filepath):
                print(f"  封面已存在，跳过: {filename}")
                return filepath
            
            print(f"  正在下载封面: {url[:80]}...")
            
            headers = {
                'User-Agent': random.choice(self.user_agents),
                'Accept': 'image/webp,image/apng,image/*,*/*;q=0.8',
                'Referer': 'https://www.filmaffinity.com/'
            }
            
            response = self.session.get(url, headers=headers, timeout=30)
            response.raise_for_status()
            
            with open(filepath, 'wb') as f:
                f.write(response.content)
            
            print(f"  封面下载成功: {filename}")
            return filepath
        except Exception as e:
            print(f"  封面下载失败: {str(e)[:50]}")
            return None
    
    def is_cached(self, movie_id):
        return movie_id in self.crawled_ids
    
    def add_to_cache(self, movie_id):
        self.crawled_ids.add(movie_id)
        self.save_cache()
    
    def fetch_movie_list(self):
        # 使用 FilmAffinity 网站
        url = "https://www.filmaffinity.com/en/topgen.php?genres=&fromyear=2000&toyear=2023&country=&nodoc"
        
        max_retries = 3
        for retry in range(max_retries):
            try:
                time.sleep(random.uniform(2, 5))
                
                response = self.session.get(
                    url,
                    headers=self.get_headers(),
                    timeout=30
                )
                
                if response.status_code == 403:
                    print(f"  遇到403限制，等待10秒后重试...")
                    time.sleep(10)
                    continue
                
                if response.status_code != 200:
                    print(f"  请求失败: {response.status_code}")
                    time.sleep(5)
                    continue
                
                return response.text
                
            except Exception as e:
                print(f"  获取电影列表异常: {str(e)[:40]}")
                time.sleep(random.uniform(5, 10))
        
        return None
    
    def parse_movie_list(self, html):
        if not html:
            return []
        
        movies = []
        
        try:
            # 提取电影信息
            pattern = r'<div class="top-movie">.*?<a href="(.*?)">.*?<img src="(.*?)".*?alt="(.*?)".*?<div class="avg-rating">(.*?)</div>'
            matches = re.findall(pattern, html, re.DOTALL)
            
            for i, match in enumerate(matches[:100]):  # 只取前100个
                try:
                    href, image_url, title, rating = match
                    movie_url = f"https://www.filmaffinity.com{href}"
                    
                    movies.append({
                        'id': f"fa_{i + 1}",
                        'title': title.strip(),
                        'rating': rating.strip(),
                        'url': movie_url,
                        'cover_url': image_url.strip()
                    })
                    
                except Exception as e:
                    print(f"  解析电影项失败: {str(e)[:30]}")
                    continue
        except Exception as e:
            print(f"  解析电影列表失败: {str(e)[:30]}")
        
        return movies
    
    def fetch_movie_detail(self, url):
        max_retries = 3
        for retry in range(max_retries):
            try:
                time.sleep(random.uniform(3, 7))
                
                response = self.session.get(
                    url,
                    headers=self.get_headers(referer='https://www.filmaffinity.com/en/topgen.php'),
                    timeout=30
                )
                
                if response.status_code == 403:
                    print(f"  遇到403限制，等待10秒后重试...")
                    time.sleep(10)
                    continue
                
                if response.status_code != 200:
                    print(f"  获取详情失败: {response.status_code}")
                    return {}
                
                return response.text
                
            except Exception as e:
                print(f"  获取详情异常: {str(e)[:40]}")
                time.sleep(random.uniform(5, 10))
        
        return None
    
    def parse_movie_detail(self, html):
        detail = {}
        if not html:
            return detail
        
        try:
            # 获取类型
            genres = []
            genre_pattern = r'<span itemprop="genre">(.*?)</span>'
            genre_matches = re.findall(genre_pattern, html)
            for genre in genre_matches[:5]:  # 最多取5个类型
                genres.append(genre.strip())
            if genres:
                detail['types'] = genres
            
            # 获取地区
            regions = []
            country_pattern = r'<dt>Country</dt>.*?<dd>(.*?)</dd>'
            country_match = re.search(country_pattern, html, re.DOTALL)
            if country_match:
                countries = country_match.group(1).strip().split(', ')
                for country in countries:
                    regions.append(country.strip())
            if regions:
                detail['regions'] = regions
            
            # 获取上映日期
            release_date = ''
            date_pattern = r'<dt>Release Date</dt>.*?<dd>(.*?)</dd>'
            date_match = re.search(date_pattern, html, re.DOTALL)
            if date_match:
                release_date = date_match.group(1).strip()
            if release_date:
                detail['release_date'] = release_date
            
            # 获取导演
            directors = []
            director_pattern = r'<dt>Director</dt>.*?<dd>(.*?)</dd>'
            director_match = re.search(director_pattern, html, re.DOTALL)
            if director_match:
                director_links = re.findall(r'<a href=".*?">(.*?)</a>', director_match.group(1))
                for director in director_links[:2]:  # 最多取2个导演
                    directors.append(director.strip())
            if directors:
                detail['directors'] = directors
            
            # 获取演员
            actors = []
            actor_pattern = r'<dt>Cast</dt>.*?<dd>(.*?)</dd>'
            actor_match = re.search(actor_pattern, html, re.DOTALL)
            if actor_match:
                actor_links = re.findall(r'<a href=".*?">(.*?)</a>', actor_match.group(1))
                for actor in actor_links[:5]:  # 最多取5个演员
                    actors.append(actor.strip())
            if actors:
                detail['actors'] = actors
            
            # 获取投票数
            vote_count = 0
            vote_pattern = r'([\d,]+)\s*votes'
            vote_match = re.search(vote_pattern, html)
            if vote_match:
                vote_count = int(vote_match.group(1).replace(',', ''))
            detail['vote_count'] = vote_count
            
        except Exception as e:
            print(f"  解析详情错误: {str(e)[:30]}")
        
        return detail
    
    def crawl_single_movie(self, movie_data):
        movie_id = movie_data.get('id')
        title = movie_data.get('title', '未知')
        
        if self.is_cached(movie_id):
            print(f"  跳过已缓存的电影: {title} (ID: {movie_id})")
            return False
        
        print(f"\n[{len(self.movies)+1}] {title}")
        print(f"  ID: {movie_id}")
        
        # 获取电影详情
        detail = {}
        if movie_data.get('url'):
            print(f"  正在获取详情信息...")
            html = self.fetch_movie_detail(movie_data.get('url'))
            if html:
                detail = self.parse_movie_detail(html)
        
        # 构建电影数据
        movie = {
            'id': movie_id,
            'title': title,
            'rating': float(movie_data.get('rating', 0)) if movie_data.get('rating') else None,
            'cover_url': movie_data.get('cover_url', ''),
            'url': movie_data.get('url', ''),
            'regions': detail.get('regions', []),
            'types': detail.get('types', []),
            'release_date': detail.get('release_date', ''),
            'vote_count': detail.get('vote_count', 0),
            'crawl_time': time.strftime('%Y-%m-%d %H:%M:%S')
        }
        
        # 下载封面
        if movie.get('cover_url'):
            cover_path = self.download_image(movie.get('cover_url'), movie_id)
            if cover_path:
                movie['cover_local'] = cover_path
        
        # 添加导演和演员信息
        if detail.get('directors'):
            movie['directors'] = detail['directors']
        if detail.get('actors'):
            movie['actors'] = detail['actors']
        
        # 打印电影信息
        if movie.get('directors'):
            print(f"  导演: {', '.join(movie['directors'][:2])}")
        if movie.get('actors'):
            print(f"  主演: {', '.join(movie['actors'][:3])}")
        if movie.get('types'):
            print(f"  类型: {', '.join(movie['types'])}")
        if movie.get('release_date'):
            print(f"  上映日期: {movie['release_date']}")
        if movie.get('rating'):
            print(f"  评分: {movie['rating']}")
        if movie.get('vote_count'):
            print(f"  投票数: {movie['vote_count']}")
        if movie.get('regions'):
            print(f"  地区: {', '.join(movie['regions'])}")
        
        self.movies.append(movie)
        self.add_to_cache(movie_id)
        self.save_data()
        print(f"  ✓ 已保存，当前共 {len(self.movies)} 部外国电影")
        
        return True
    
    def start(self):
        print("=" * 70)
        print(f"外国电影爬虫启动")
        print(f"目标: {self.max_movies} 部外国电影")
        print(f"当前: {len(self.movies)} 部电影")
        print(f"已缓存: {len(self.crawled_ids)} 个ID")
        print(f"封面保存: {self.image_dir}/")
        print(f"数据保存: {self.data_file}")
        print(f"缓存文件: {self.cache_file}")
        print("说明: 从FilmAffinity爬取外国电影数据")
        print("=" * 70)
        
        # 获取电影列表
        print("正在获取FilmAffinity电影列表...")
        html = self.fetch_movie_list()
        if not html:
            print("获取电影列表失败！")
            return
        
        movie_list = self.parse_movie_list(html)
        print(f"成功获取 {len(movie_list)} 部电影")
        
        # 开始爬取
        new_movies = 0
        for movie_data in movie_list:
            if len(self.movies) >= self.max_movies:
                break
            
            if self.crawl_single_movie(movie_data):
                new_movies += 1
                
                # 每爬取几部电影后休息一下
                if new_movies % 5 == 0:
                    delay = random.uniform(10, 15)
                    print(f"\n已爬取 {new_movies} 部电影，休息 {delay:.1f} 秒...")
                    time.sleep(delay)
        
        print("\n" + "=" * 70)
        print(f"爬取完成！最终获取: {len(self.movies)} 部外国电影")
        print(f"数据已保存到: {self.data_file}")
        print(f"缓存已保存到: {self.cache_file}")
        print("=" * 70)

if __name__ == "__main__":
    crawler = ForeignMovieCrawler(target_count=1000)
    crawler.start()
