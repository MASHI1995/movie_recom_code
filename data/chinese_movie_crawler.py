import requests
import json
import time
import random
import os
from pathlib import Path
import hashlib
import re

class ChineseMovieCrawler:
    def __init__(self, target_count=1000):
        self.user_agents = [
            'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
        ]
        
        self.max_movies = target_count
        self.image_dir = 'movie_covers'
        self.data_file = 'chinese_movies.json'
        self.cache_file = 'crawled_cache.json'
        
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
            'Accept-Language': 'zh-CN,zh;q=0.9,en;q=0.8',
            'Connection': 'keep-alive'
        }
        if referer:
            headers['Referer'] = referer
        return headers
    
    def solve_verification(self, html):
        tok_start = html.find('id="tok"')
        if tok_start == -1:
            return None
        
        value_start = html.find('value="', tok_start)
        if value_start == -1:
            return None
        
        value_start += len('value="')
        value_end = html.find('"', value_start)
        tok = html[value_start:value_end]
        
        cha_start = html.find('id="cha"')
        if cha_start == -1:
            return None
        
        value_start = html.find('value="', cha_start)
        if value_start == -1:
            return None
        
        value_start += len('value="')
        value_end = html.find('"', value_start)
        cha = html[value_start:value_end]
        
        red_start = html.find('id="red"')
        if red_start == -1:
            return None
        
        value_start = html.find('value="', red_start)
        if value_start == -1:
            return None
        
        value_start += len('value="')
        value_end = html.find('"', value_start)
        red = html[value_start:value_end]
        
        print("  正在计算验证值...")
        nonce = 0
        target = '0000'
        start_time = time.time()
        
        while True:
            nonce += 1
            data = cha + str(nonce)
            hash_result = hashlib.sha512(data.encode()).hexdigest()
            
            if hash_result.startswith(target):
                print(f"  找到验证值，耗时: {time.time() - start_time:.2f}秒")
                break
            
            if nonce % 500000 == 0:
                print(f"  已尝试 {nonce} 次...")
        
        return {
            'tok': tok,
            'cha': cha,
            'sol': str(nonce),
            'red': red
        }
    
    def get_with_verification(self, url, max_retries=3):
        for retry in range(max_retries):
            try:
                response = self.session.get(
                    url,
                    headers=self.get_headers(),
                    timeout=30
                )
                
                if 'sec' in response.text or '载入中' in response.text or '安全验证' in response.text:
                    print(f"  遇到安全验证，正在解决... (第{retry+1}次)")
                    challenge = self.solve_verification(response.text)
                    
                    if challenge:
                        post_url = 'https://movie.douban.com/c'
                        post_data = {
                            'tok': challenge['tok'],
                            'cha': challenge['cha'],
                            'sol': challenge['sol'],
                            'red': challenge['red']
                        }
                        
                        response = self.session.post(
                            post_url,
                            data=post_data,
                            headers=self.get_headers(referer=url),
                            timeout=30,
                            allow_redirects=True
                        )
                        
                        response = self.session.get(
                            url,
                            headers=self.get_headers(referer=post_url),
                            timeout=30
                        )
                        
                        if 'sec' not in response.text and '载入中' not in response.text and '安全验证' not in response.text:
                            print("  验证成功！")
                            return response
                
                if response.status_code == 200:
                    return response
                    
            except Exception as e:
                print(f"  请求异常: {str(e)[:40]}")
            
            time.sleep(random.uniform(30, 60))
        
        return None
    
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
                'Accept-Language': 'zh-CN,zh;q=0.9,en;q=0.8',
                'Referer': 'https://movie.douban.com/'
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
    
    def fetch_movie_list(self, start=0):
        url = "https://movie.douban.com/j/chart/top_list"
        params = {
            'type': '24',
            'interval_id': '100:90',
            'action': '',
            'start': start,
            'limit': '20'
        }
        
        max_retries = 3
        for retry in range(max_retries):
            try:
                time.sleep(random.uniform(1, 3))
                
                response = self.session.get(
                    url,
                    params=params,
                    headers=self.get_headers(referer='https://movie.douban.com/chart'),
                    timeout=20
                )
                
                if response.status_code == 403:
                    print(f"  遇到403限制，等待30秒后重试...")
                    time.sleep(30)
                    continue
                
                if response.status_code != 200:
                    time.sleep(15)
                    continue
                
                data = response.json()
                return data
                
            except Exception as e:
                time.sleep(random.uniform(5, 10))
        
        return []
    
    def parse_movie_detail(self, html):
        detail = {}
        
        try:
            year_match = re.search(r'<span class="year">\((\d{4})\)</span>', html)
            if year_match:
                detail['year'] = year_match.group(1)
            
            director_match = re.search(r'导演:</span> <span class="attrs">(.*?)</span>', html, re.S)
            if director_match:
                directors = re.findall(r'<a href=".*?">(.*?)</a>', director_match.group(1))
                if directors:
                    detail['directors'] = directors
            
            actor_match = re.search(r'主演:</span> <span class="attrs">(.*?)</span>', html, re.S)
            if actor_match:
                actors = re.findall(r'<a href=".*?">(.*?)</a>', actor_match.group(1))
                if actors:
                    detail['actors'] = actors[:8]
            
            genre_match = re.search(r'类型:</span>(.*?)<br/>', html, re.S)
            if genre_match:
                genres = re.findall(r'<span property="v:genre">(.*?)</span>', genre_match.group(1))
                if genres:
                    detail['genres'] = genres
            
            country_match = re.search(r'制片国家/地区:</span>(.*?)<br/>', html)
            if country_match:
                countries = country_match.group(1).strip().split('/')
                detail['countries'] = [c.strip() for c in countries]
            
            date_match = re.search(r'<span property="v:initialReleaseDate" content=".*?">(.*?)</span>', html)
            if date_match:
                detail['release_date'] = date_match.group(1)
            
            runtime_match = re.search(r'<span property="v:runtime" content=".*?">(.*?)</span>', html)
            if runtime_match:
                detail['runtime'] = runtime_match.group(1)
            
            rating_count_match = re.search(r'property="v:votes">(\d+)</span>', html)
            if rating_count_match:
                detail['rating_count'] = int(rating_count_match.group(1))
            
            summary_match = re.search(r'<span property="v:summary" class="">\s*(.*?)\s*</span>', html, re.S)
            if summary_match:
                summary = re.sub(r'<.*?>', '', summary_match.group(1)).strip()
                if len(summary) > 500:
                    summary = summary[:500] + '...'
                detail['summary'] = summary
            
        except Exception as e:
            print(f"  解析详情错误: {str(e)[:30]}")
        
        return detail
    
    def fetch_movie_detail(self, url):
        max_retries = 3
        for retry in range(max_retries):
            try:
                time.sleep(random.uniform(3, 7))
                
                response = self.get_with_verification(url, max_retries=2)
                
                if response and response.status_code == 200:
                    return self.parse_movie_detail(response.text)
                
            except Exception as e:
                print(f"  获取详情异常: {str(e)[:40]}")
                time.sleep(random.uniform(20, 30))
        
        return {}
    
    def is_chinese_movie(self, movie_data, detail):
        countries = movie_data.get('regions', [])
        if detail and detail.get('countries'):
            countries = detail.get('countries', [])
        
        for country in countries:
            if '中国' in country or '大陆' in country or '香港' in country or '台湾' in country:
                return True
        
        return False
    
    def has_required_info(self, detail):
        has_directors = detail and detail.get('directors') and len(detail.get('directors', [])) > 0
        has_actors = detail and detail.get('actors') and len(detail.get('actors', [])) > 0
        return has_directors and has_actors
    
    def crawl_single_movie(self, movie_data):
        movie_id = movie_data.get('id')
        title = movie_data.get('title', '未知')
        
        if self.is_cached(movie_id):
            print(f"  跳过已缓存的电影: {title} (ID: {movie_id})")
            return False
        
        print(f"\n[{len(self.movies)+1}] {title}")
        print(f"  ID: {movie_id}")
        
        detail = {}
        if movie_data.get('url'):
            print(f"  正在获取详情信息...")
            detail = self.fetch_movie_detail(movie_data.get('url'))
            
            if not self.is_chinese_movie(movie_data, detail):
                print(f"  跳过非中国电影")
                self.add_to_cache(movie_id)
                return False
            
            if not self.has_required_info(detail):
                print(f"  跳过，导演或演员信息为空")
                self.add_to_cache(movie_id)
                return False
        else:
            print(f"  跳过，没有详情URL")
            self.add_to_cache(movie_id)
            return False
        
        movie = {
            'id': movie_id,
            'title': title,
            'rating': float(movie_data.get('rating', [0])[0]) if movie_data.get('rating') else None,
            'cover_url': movie_data.get('cover_url'),
            'url': movie_data.get('url'),
            'regions': movie_data.get('regions', []),
            'types': movie_data.get('types', []),
            'release_date': movie_data.get('release_date'),
            'vote_count': movie_data.get('vote_count'),
            'crawl_time': time.strftime('%Y-%m-%d %H:%M:%S')
        }
        
        if movie.get('cover_url'):
            cover_path = self.download_image(movie.get('cover_url'), movie_id)
            movie['cover_local'] = cover_path
        
        movie.update(detail)
        
        if detail.get('directors'):
            print(f"  导演: {', '.join(detail['directors'][:2])}")
        if detail.get('actors'):
            print(f"  主演: {', '.join(detail['actors'][:3])}")
        if detail.get('genres'):
            print(f"  类型: {', '.join(detail['genres'])}")
        if detail.get('year'):
            print(f"  年份: {detail['year']}")
        
        self.movies.append(movie)
        self.add_to_cache(movie_id)
        self.save_data()
        print(f"  ✓ 已保存，当前共 {len(self.movies)} 部中国电影")
        
        return True
    
    def start(self):
        print("=" * 70)
        print(f"中国电影爬虫启动")
        print(f"目标: {self.max_movies} 部中国电影")
        print(f"当前: {len(self.movies)} 部电影")
        print(f"已缓存: {len(self.crawled_ids)} 个ID")
        print(f"封面保存: {self.image_dir}/")
        print(f"数据保存: {self.data_file}")
        print(f"缓存文件: {self.cache_file}")
        print("说明: 只保留有导演和演员信息的中国电影，已缓存的电影不再爬取")
        print("=" * 70)
        
        start = 0
        consecutive_empty = 0
        
        while consecutive_empty < 5 and len(self.movies) < self.max_movies:
            print(f"\n正在爬取第 {start//20 + 1} 页...")
            
            page_movies = self.fetch_movie_list(start=start)
            
            if not page_movies:
                consecutive_empty += 1
                print(f"  没有数据")
            else:
                consecutive_empty = 0
                new_movies = 0
                
                for movie_data in page_movies:
                    if len(self.movies) >= self.max_movies:
                        break
                    
                    if self.crawl_single_movie(movie_data):
                        new_movies += 1
                
                print(f"\n  本页新增: {new_movies} 部中国电影")
            
            start += 20
            
            if consecutive_empty < 5 and len(self.movies) < self.max_movies:
                delay = random.uniform(5, 10)
                print(f"  等待 {delay:.1f} 秒...")
                time.sleep(delay)
        
        print("\n" + "=" * 70)
        print(f"爬取完成！最终获取: {len(self.movies)} 部中国电影")
        print(f"数据已保存到: {self.data_file}")
        print(f"缓存已保存到: {self.cache_file}")
        print("=" * 70)

if __name__ == "__main__":
    crawler = ChineseMovieCrawler(target_count=2000)
    crawler.start()
