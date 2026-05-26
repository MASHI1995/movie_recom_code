from py2neo import Graph
from predict import predict
import os
import random

class neo4j_db():
    '''neo4j的操作'''

    def __init__(self):
        self.graph = Graph(
            host="127.0.0.1",  # neo4j 搭载服务器的ip地址，ifconfig可获取到
            port=7687,  # neo4j 服务器监听的端口号
            user="neo4j",  # 数据库user name，如果没有更改过，应该是neo4j
            password="123456")
        
        self.covers_dir = os.path.join(os.path.dirname(os.path.dirname(__file__)), 
                                        'knowledge-demo-web', 'public', 'movie_covers')
        self.available_covers = self._load_available_covers()

        sql = 'MATCH (n) RETURN DISTINCT labels(n) AS labels'
        result = self.graph.run(sql)
        self.label_lists = []
        for lin in result:
            self.label_lists.append(lin[0][0])

        sql = 'MATCH (n) RETURN n.name as name,labels(n) AS labels'
        result = self.graph.run(sql)
        self.entity_dict = {}
        for lin in result:
            self.entity_dict[lin['name']] = lin['labels'][0]
        self.entity_list = [lin for lin in self.entity_dict]
        self.region_words = set(self.entity_list)

        sql = "match (m:Movie) return m.name as name"
        result = self.graph.run(sql).data()
        self.movie_list = [lin['name'] for lin in result]
        print(f"加载了 {len(self.movie_list)} 部电影")
        print(f"可用封面图片: {len(self.available_covers)} 张")
        self.prompt = "基于电影知识图谱，请你帮我回答以下问题："

    def _load_available_covers(self):
        '''加载所有可用的封面图片'''
        covers = set()
        if os.path.exists(self.covers_dir):
            for f in os.listdir(self.covers_dir):
                if f.endswith('.webp'):
                    covers.add(f.replace('.webp', ''))
        return covers

    def get_local_image(self, movie_id):
        '''获取本地图片路径，如果不存在则返回随机图片'''
        if movie_id and str(movie_id) in self.available_covers:
            return f"/static/movie_covers/{movie_id}.webp"
        elif self.available_covers:
            random_id = random.choice(list(self.available_covers))
            return f"/static/movie_covers/{random_id}.webp"
        return ''

    def get_cover_node_image(self, cover_name):
        '''根据CoverLocal节点的name生成可直接访问的图片地址'''
        if not cover_name:
            return ''
        filename = os.path.basename(str(cover_name).replace('\\', '/'))
        if filename:
            return f"/static/movie_covers/{filename}"
        return ''

    def normalize_node_for_frontend(self, node):
        '''统一给前端补充可显示的图片字段'''
        if 'movie_id' in node:
            node['local_image'] = self.get_local_image(node['movie_id'])
            del node['movie_id']
        elif node.get('type') == 'CoverLocal' and node.get('name'):
            node['local_image'] = self.get_cover_node_image(node['name'])

        if 'picture' in node:
            del node['picture']

        return node

    def get_kg_new(self, entity, rel):
        if entity and rel:
            sql = "match (n)-[r1]-(m) where n.name =~ '(?i).*%s.*' and type(r1)='%s' return n.name as start_entity,id(n) as start_id ,type(r1) as rel1," \
                  "m.name as end_entity,id(m) as end_id,labels(n) as start_label,labels(m) as end_label," \
                  "properties(n) AS start_properties,properties(m) AS end_properties" % (entity, rel)
        elif entity:
            sql = "match (n)-[r1]-(m) where n.name=~ '(?i).*%s.*' return n.name as start_entity,id(n) as start_id ,type(r1) as rel1," \
                  "m.name as end_entity,id(m) as end_id,labels(n) as start_label,labels(m) as end_label," \
                  "properties(n) AS start_properties,properties(m) AS end_properties" % (entity)
        else:
            sql = "match (n)-[r1]->(m) return n.name as start_entity,id(n) as start_id ,type(r1) as rel1," \
                  "m.name as end_entity,id(m) as end_id,labels(n) as start_label,labels(m) as end_label," \
                  "properties(n) AS start_properties,properties(m) AS end_properties limit 100"

        result = self.graph.run(sql).data()
        nodes = []
        lines = []
        id_list = []

        if result:
            for lin in result:
                if lin['rel1'] in ['desc', 'picture', 'baike']:
                    continue

                start_node = {
                    'id': lin['start_id'],
                    'name': lin['start_entity'],
                    'type': lin['start_label'][0]
                }
                for key in lin['start_properties']:
                    start_node[key] = lin['start_properties'][key]
                start_node = self.normalize_node_for_frontend(start_node)

                end_node = {
                    'id': lin['end_id'],
                    'name': lin['end_entity'],
                    'type': lin['end_label'][0]
                }
                for key in lin['end_properties']:
                    end_node[key] = lin['end_properties'][key]
                end_node = self.normalize_node_for_frontend(end_node)

                if lin['start_id'] not in id_list:
                    id_list.append(lin['start_id'])
                    nodes.append(start_node)

                if lin['end_id'] not in id_list:
                    id_list.append(lin['end_id'])
                    nodes.append(end_node)

                if lin['rel1']:
                    lines.append({
                        'from': lin['start_id'],
                        'to': lin['end_id'],
                        'text': lin['rel1']
                    })

        json_data = {'nodes': nodes, 'lines': lines}
        print(json_data)
        return json_data

    def search_data(self,entity):
        '''
        查询电影 - 返回更详细的信息
        '''
        result_data = []
        if entity:
            # 查询电影及其相关信息
            sql = """
            match (m:Movie) 
            where m.name =~ '(?i).*%s.*' 
            return m.movie_id as id, m.name as name, m.picture as picture, m.url as url
            limit 20
            """ % (entity)
            result = self.graph.run(sql).data()
            for lin in result:
                movie_data = {
                    'id': lin.get('id', ''),
                    'name': lin['name'], 
                    'image': lin.get('picture', ''),
                    'url': lin.get('url', ''),
                    'local_image': self.get_local_image(lin.get('id', ''))
                }
                
                # 获取评分
                rating_sql = f'match (m:Movie {{movie_id: "{lin.get("id", "")}"}})-[:有评分]->(r:Rating) return r.name as rating'
                rating_result = self.graph.run(rating_sql).data()
                if rating_result:
                    movie_data['rating'] = rating_result[0].get('rating', '')
                
                # 获取地区
                regions_sql = f'match (m:Movie {{movie_id: "{lin.get("id", "")}"}})-[:来自]->(r:Region) return r.name as region'
                regions_result = self.graph.run(regions_sql).data()
                movie_data['regions'] = [r['region'] for r in regions_result if r.get('region')]
                
                # 获取类型
                types_sql = f'match (m:Movie {{movie_id: "{lin.get("id", "")}"}})-[:类型]->(t:Type) return t.name as type'
                types_result = self.graph.run(types_sql).data()
                movie_data['types'] = [t['type'] for t in types_result if t.get('type')]
                
                # 获取上映日期
                date_sql = f'match (m:Movie {{movie_id: "{lin.get("id", "")}"}})-[:上映日期]->(d:ReleaseDate) return d.name as date'
                date_result = self.graph.run(date_sql).data()
                if date_result:
                    movie_data['release_date'] = date_result[0].get('date', '')
                
                result_data.append(movie_data)
        else:
            # 查询所有电影
            sql = """
            match (m:Movie) 
            return m.movie_id as id, m.name as name, m.picture as picture, m.url as url
            limit 10
            """
            result = self.graph.run(sql).data()
            for lin in result:
                movie_data = {
                    'id': lin.get('id', ''),
                    'name': lin['name'], 
                    'image': lin.get('picture', ''),
                    'url': lin.get('url', ''),
                    'local_image': self.get_local_image(lin.get('id', ''))
                }
                
                # 获取评分
                rating_sql = f'match (m:Movie {{movie_id: "{lin.get("id", "")}"}})-[:有评分]->(r:Rating) return r.name as rating'
                rating_result = self.graph.run(rating_sql).data()
                if rating_result:
                    movie_data['rating'] = rating_result[0].get('rating', '')
                
                # 获取地区
                regions_sql = f'match (m:Movie {{movie_id: "{lin.get("id", "")}"}})-[:来自]->(r:Region) return r.name as region'
                regions_result = self.graph.run(regions_sql).data()
                movie_data['regions'] = [r['region'] for r in regions_result if r.get('region')]
                
                # 获取类型
                types_sql = f'match (m:Movie {{movie_id: "{lin.get("id", "")}"}})-[:类型]->(t:Type) return t.name as type'
                types_result = self.graph.run(types_sql).data()
                movie_data['types'] = [t['type'] for t in types_result if t.get('type')]
                
                # 获取上映日期
                date_sql = f'match (m:Movie {{movie_id: "{lin.get("id", "")}"}})-[:上映日期]->(d:ReleaseDate) return d.name as date'
                date_result = self.graph.run(date_sql).data()
                if date_result:
                    movie_data['release_date'] = date_result[0].get('date', '')
                
                result_data.append(movie_data)
        return result_data

    def get_movie_by_name(self, name):
        '''
        根据电影名称精确查询电影信息
        '''
        sql = """
        match (m:Movie) 
        where m.name = '%s' 
        return m.movie_id as id, m.name as name, m.picture as picture, m.url as url
        limit 1
        """ % (name.replace("'", "\\'"))
        result = self.graph.run(sql).data()
        if not result:
            return None
        
        lin = result[0]
        movie_data = {
            'id': lin.get('id', ''),
            'name': lin['name'], 
            'image': lin.get('picture', ''),
            'url': lin.get('url', ''),
            'local_image': self.get_local_image(lin.get('id', ''))
        }
        
        movie_id = lin.get('id', '')
        
        rating_sql = f'match (m:Movie {{movie_id: "{movie_id}"}})-[:有评分]->(r:Rating) return r.name as rating'
        rating_result = self.graph.run(rating_sql).data()
        if rating_result:
            movie_data['rating'] = rating_result[0].get('rating', '')
        
        regions_sql = f'match (m:Movie {{movie_id: "{movie_id}"}})-[:来自]->(r:Region) return r.name as region'
        regions_result = self.graph.run(regions_sql).data()
        movie_data['regions'] = [r['region'] for r in regions_result if r.get('region')]
        
        types_sql = f'match (m:Movie {{movie_id: "{movie_id}"}})-[:类型]->(t:Type) return t.name as type'
        types_result = self.graph.run(types_sql).data()
        movie_data['types'] = [t['type'] for t in types_result if t.get('type')]
        
        date_sql = f'match (m:Movie {{movie_id: "{movie_id}"}})-[:上映日期]->(d:ReleaseDate) return d.name as date'
        date_result = self.graph.run(date_sql).data()
        if date_result:
            movie_data['release_date'] = date_result[0].get('date', '')
        
        return movie_data

    def predict_list(self,entity):
        '''
        电影推荐 - 返回完整的电影信息
        '''
        result_list_ = []
        result_list = predict(entity)
        print(f"原始推荐结果: {result_list}")
        
        for ll in result_list:
            if ll in self.movie_list:
                result_list_.append(ll)
        
        print(f"过滤后推荐结果: {result_list_}")
        
        recommend_names = result_list_[:3] if result_list_ else (
            self.movie_list[3:6] if entity in self.movie_list[:3] else self.movie_list[:3]
        )
        
        result_data = []
        for name in recommend_names:
            movie_info = self.get_movie_by_name(name)
            if movie_info:
                result_data.append(movie_info)
        
        return result_data

    def chat_(self, question):
        entity = ''
        #  实体识别
        max_len = 0
        for lin in self.entity_list:
            if str(lin) in question and len(lin) > max_len:
                entity = str(lin)
                max_len = len(lin)
        if entity:
            context = self.chat_neo4j(entity)
            answer = self.llm_extra(question,context)
        else:
            answer = self.llm_extra(question,'')
        return answer

    def chat_neo4j(self, entity):
        '''问答流程'''

        context = ''

        #  知识问答
        sql = "match p=(n)-[r]-(m) where n.name='%s' return m.name as name,type(r) as rname"%(entity)
        result = self.graph.run(sql).data()

        if result:
            for lin in result:
                if not context:
                    context = entity+'的'+str(lin['rname'])+'为'+str(lin['name'])+'\n'
                else:
                    context = context+'，'+entity+'的'+str(lin['rname'])+'为'+str(lin['name'])+'\n'

        return context

    def llm_extra(self,question,context):
        '''
        qwen大模型
        :param text:
        :param prompt:
        :return:
        '''
        from http import HTTPStatus
        import dashscope
        self.prompt = '你是一个电影知识问答专家，请根据我的问题，从以下知识中回答我的问题,如果没有可以结合大模型能力回答：\n{context}\n\n问题：{question}\n\n答案：'
        dashscope.api_key = 'sk-6b9d0adadea742b5a2410fc8058f9d84'
        messages = [{'role': 'user', 'content': self.prompt.replace('{context}', context).replace('{question}', question)}]
        try:
            response = dashscope.Generation.call(
                "qwen-plus",
                messages=messages,
                result_format='message',  # set the result to be "message" format.
            )
        except:
            print('调用qwen模型失败')
            return '目前无法回复你的问题'
        if response.status_code == HTTPStatus.OK:

            return response['output']['choices'][0]['message']['content']
        else:
            print('Request id: %s, Status code: %s, error code: %s, error message: %s' % (
                response.request_id, response.status_code,
                response.code, response.message
            ))
            return '目前无法回复你的问题'
