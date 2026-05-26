import json
from py2neo import Graph
from tqdm import tqdm

# 定义import_db类，用于实现知识图谱数据导入功能
class import_db(object):
    '''知识图谱导入'''

    # 类的初始化方法，用于建立与Neo4j数据库的连接
    def __init__(self):
        # 创建Graph对象，建立与Neo4j数据库的连接
        self.g = Graph(
            host="127.0.0.1",  # neo4j 搭载服务器的ip地址，ifconfig可获取到
            port=7687,  # neo4j 服务器监听的端口号
            user="neo4j",  # 数据库用户名，默认通常为neo4j
            password="123456"  # 数据库密码
        )

    # 定义数据导入方法，实现将电影数据导入到Neo4j知识图谱
    def import_movie_data(self):
        # 初始化Cypher语句列表，首个语句用于清空数据库中所有节点和关系（避免数据重复）
        sqls = ['match (n) detach delete n']
        
        # 读取电影数据文件
        with open('chinese_movies.json', 'r', encoding='utf-8') as f:
            data1 = json.load(f)
        with open('foreign_movies.json', 'r', encoding='utf-8') as f:
            data2 = json.load(f)
        movies1 = data1.get('movies', [])
        movies2 = data2.get('movies', [])
        movies = movies1 + movies2
        print(f"开始导入 {len(movies)} 部电影数据...")
        total_list = []
        for movie in movies:
            movie_id = movie.get('id', '')
            if not movie_id:
                continue

            # 提取所有字段
            title = movie.get('title', '')
            rating = movie.get('rating', '')
            cover_url = movie.get('cover_url', '')
            url = movie.get('url', '')
            regions = movie.get('regions', [])
            types = movie.get('types', [])
            release_date = movie.get('release_date', '')
            vote_count = movie.get('vote_count', '')
            crawl_time = movie.get('crawl_time', '')
            cover_local = movie.get('cover_local', '')

            # 创建电影节点（只保留id）
            sqls.append(f'merge (m:Movie {{movie_id: "{movie_id}",name: "{title}",picture: "{cover_url}",url: "{url}"}})')

            # # 处理标题节点
            # if title.strip():
            #     sqls.append(f'merge (t:Title {{name: "{title}",picture: "{cover_url}"}})')
            #     sqls.append(f'match (m:Movie {{id: "{movie_id}"}}),(t:Title {{name: "{title}"}}) merge (m)-[rel:有标题]->(t)')

            # 处理评分节点
            if rating:
                sqls.append(f'merge (r:Rating {{name: "{rating}"}})')
                sqls.append(f'match (m:Movie {{movie_id: "{movie_id}"}}),(r:Rating {{name: "{rating}"}}) merge (m)-[rel:有评分]->(r)')
            # # 处理封面URL节点
            # if cover_url.strip():
            #     sqls.append(f'merge (c:CoverUrl {{url: "{cover_url}"}})')
            #     sqls.append(f'match (m:Movie {{id: "{movie_id}"}}),(c:CoverUrl {{url: "{cover_url}"}}) merge (m)-[rel:有封面URL]->(c)')

            # # 处理电影URL节点
            # if url.strip():
            #     sqls.append(f'merge (u:Url {{url: "{url}"}})')
            #     sqls.append(f'match (m:Movie {{id: "{movie_id}"}}),(u:Url {{url: "{url}"}}) merge (m)-[rel:有链接]->(u)')

            # 处理上映日期节点
            if release_date.strip():
                sqls.append(f'merge (d:ReleaseDate {{name: "{release_date}"}})')
                sqls.append(f'match (m:Movie {{movie_id: "{movie_id}"}}),(d:ReleaseDate {{name: "{release_date}"}}) merge (m)-[rel:上映日期]->(d)')

            # 处理投票数节点
            if vote_count:
                sqls.append(f'merge (v:VoteCount {{name: "{vote_count}"}})')
                sqls.append(f'match (m:Movie {{movie_id: "{movie_id}"}}),(v:VoteCount {{name: "{vote_count}"}}) merge (m)-[rel:有投票数]->(v)')

            # 处理爬取时间节点
            # if crawl_time.strip():
            #     sqls.append(f'merge (ct:CrawlTime {{time: "{crawl_time}"}})')
            #     sqls.append(f'match (m:Movie {{id: "{movie_id}"}}),(ct:CrawlTime {{time: "{crawl_time}"}}) merge (m)-[rel:爬取时间]->(ct)')
            #
            # 处理本地封面路径节点
            if cover_local.strip():
                sqls.append(f'merge (cl:CoverLocal {{name: "{cover_local}"}})')
                sqls.append(f'match (m:Movie {{movie_id: "{movie_id}"}}),(cl:CoverLocal {{name: "{cover_local}"}}) merge (m)-[rel:有本地封面]->(cl)')

            # 处理地区节点
            for region in regions:
                if region.strip():
                    sqls.append(f'merge (r:Region {{name: "{region}"}})')
                    sqls.append(f'match (m:Movie {{movie_id: "{movie_id}"}}),(r:Region {{name: "{region}"}}) merge (m)-[rel:来自]->(r)')
                    total_list.append([title, 'region', region])
            # 处理类型节点
            for movie_type in types:
                if movie_type.strip():
                    sqls.append(f'merge (t:Type {{name: "{movie_type}"}})')
                    sqls.append(f'match (m:Movie {{movie_id: "{movie_id}"}}),(t:Type {{name: "{movie_type}"}}) merge (m)-[rel:类型]->(t)')
                    total_list.append([title, 'type', movie_type])
        # 执行所有Cypher语句
        with open('total.json', 'w', newline='', encoding='utf-8') as f:
            json.dump(total_list, f, ensure_ascii=False, indent=4)
        print(f"共生成 {len(sqls)} 条Cypher语句")
        for sql in tqdm(sqls, desc="Executing queries"):
            try:
                self.g.run(sql)
            except Exception as e:
                print(f"Error executing query: {sql}")
                print(e)
                continue

# 当脚本作为主程序运行时执行以下代码
if __name__ == '__main__':
    # 创建import_db类的实例
    handel = import_db()
    # 调用import_movie_data方法，执行电影数据导入操作
    handel.import_movie_data()
