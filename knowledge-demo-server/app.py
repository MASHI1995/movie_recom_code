import os
from flask import Flask, request
from flask import jsonify
from flask_cors import CORS
from db_utils import DbUtil
from jwt_util import decode, encode

from model import neo4j_db

app = Flask(__name__)
CORS(app)  # 允许所有域名访问
user_id = None

# 获取项目目录
APP_PATH = os.path.dirname(__file__)
app.config['SQLALCHEMY_DATABASE_URI'] = f'sqlite:///{APP_PATH}/database'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

# 初始化数据库
DbUtil.init_app(app)


handle = neo4j_db()


@app.before_request
def before():
    url = request.path  # 当前请求的URL
    print('url:' + url)
    # 修改：将电影列表和推荐API添加到白名单
    pass_url = ["/", "/api/login", "/api/sign_in", "/api/find_movie_list", "/api/recommend", "/api/forgot_password"]
    if url.startswith("/static") or url in pass_url:
        pass
    else:
        token = request.headers.get('Token')
        if not token:
            return jsonify({
                "code": 403,
                "msg": "您还未登录，请先登录"
            })
        else:
            global user_id
            payload = decode(token)
            user_id = payload.get('user_id') if isinstance(payload, dict) else None


# 1. 获取所有用户列表 (管理员权限)
@app.route('/api/all_users', methods=['GET'])
def all_users():
    handler = DbUtil()
    global user_id
    if handler.is_admin(user_id):
        result = handler.find_all_users()
    else:
        result = []
    return jsonify({
        "code": 200,
        "data": result if result else []
    })


# 2. 删除用户接口
@app.route('/api/delete_user', methods=['POST'])
def delete_user():
    handler = DbUtil()
    data = request.get_json() or {}
    target_id = data.get('id')

    global user_id
    success, msg = handler.delete_user(user_id, target_id)

    if success:
        return jsonify({"code": 200, "msg": msg})
    else:
        return jsonify({"code": 500, "msg": msg})


@app.route('/api/login', methods=['POST'])
def login():
    global user_id
    params = request.get_json()
    handler = DbUtil()
    user = handler.authentication(params)
    if user:
        token = encode(user.id)
        return jsonify({
            "code": 200,
            "data": token
        })
    else:
        return jsonify({
            "code": 403,
            "msg": "用户名或密码错误"
        })


# 查询用户信息
@app.route('/api/userinfo', methods=['GET', 'POST'])
def userinfo():
    handler = DbUtil()
    global user_id
    result = handler.find_user(user_id)
    return jsonify({
        "code": 200,
        "data": result
    })


@app.route('/api/sign_in', methods=['POST'])
def sign_in():
    """
    注册
    """
    data = request.get_json()
    handler = DbUtil()
    return handler.add_user(data)

@app.route('/api/forgot_password', methods=['POST'])
def forgot_password():
    data = request.get_json() or {}
    handler = DbUtil()
    success, msg = handler.forgot_password(data)
    return jsonify({
        "code": 200 if success else 500,
        "msg": msg
    })


@app.route('/api/change_password', methods=['POST'])
def change_password():
    data = request.get_json() or {}
    handler = DbUtil()
    global user_id
    success, msg = handler.change_password(user_id, data)
    return jsonify({
        "code": 200 if success else 500,
        "msg": msg
    })



@app.route('/search_name_kg', methods=['GET', 'POST'])
def search_name():
    entity = request.json.get('name')
    type = request.json.get('type')
    json_data = handle.get_kg_new(entity, type)
    return jsonify({
        "code": 200,
        "data": json_data
    })


# 编辑
@app.route("/api/update_user", methods=['PUT'])
def update_user():
    params = request.get_json() or {}
    handler = DbUtil()
    global user_id
    success, msg, data = handler.update_user(user_id, params)
    return jsonify({
        "code": 200 if success else 500,
        "msg": msg,
        "data": data or {}
    })


# 电影列表查询
@app.route('/api/find_movie_list', methods=['GET', 'POST'])
def find_movie_list():
    params = request.get_json()
    search_name = params.get("search_name")

    result = handle.search_data(search_name)
    return jsonify({
        "code": 200,
        "data": result
    })


@app.route('/chat_message', methods=['GET', 'POST'])
def chat_message():
    question = request.json.get('input')
    print(question)
    answer = handle.chat_(question)

    db_handler = DbUtil()
    db_handler.add_chat_record(user_id, question, answer)

    return jsonify({
        "code": 200,
        "data": {
            "role": "assistant",
            "content": answer
        }
    })


@app.route('/api/recommend', methods=['GET', 'POST'])
def recommend():
    params = request.get_json()
    print(params)
    name = params.get("name")
    result = handle.predict_list(name)

    db_handler = DbUtil()
    db_handler.add_recommend_record(user_id, name, result)

    return jsonify({
        "code": 200,
        "data": result
    })


@app.route('/api/chat_records', methods=['GET'])
def get_chat_records():
    page = int(request.args.get('page', 1))
    limit = int(request.args.get('limit', 10))
    db_handler = DbUtil()
    result = db_handler.get_chat_records(user_id, page, limit)
    return jsonify({
        "code": 200,
        "data": result
    })


@app.route('/api/recommend_records', methods=['GET'])
def get_recommend_records():
    page = int(request.args.get('page', 1))
    limit = int(request.args.get('limit', 10))
    db_handler = DbUtil()
    result = db_handler.get_recommend_records(user_id, page, limit)
    return jsonify({
        "code": 200,
        "data": result
    })


@app.route('/api/comments/list', methods=['GET'])
def get_movie_comments():
    movie_name = request.args.get('movie_name', '')
    db_handler = DbUtil()
    comments = db_handler.get_comments(movie_name)
    return jsonify({
        "code": 200,
        "data": comments
    })


@app.route('/api/comments/add', methods=['POST'])
def add_movie_comment():
    params = request.get_json() or {}
    movie_name = params.get('movie_name')
    content = params.get('content')

    db_handler = DbUtil()
    success, msg, comment = db_handler.add_comment(user_id, movie_name, content)
    return jsonify({
        "code": 200 if success else 500,
        "msg": msg,
        "data": comment or {}
    })


@app.route('/api/comments/delete', methods=['POST'])
def delete_movie_comment():
    params = request.get_json() or {}
    comment_id = params.get('id')

    db_handler = DbUtil()
    success, msg = db_handler.delete_comment(user_id, comment_id)
    return jsonify({
        "code": 200 if success else 500,
        "msg": msg
    })


if __name__ == '__main__':
    app.run(debug=True, port=5000, host='127.0.0.1', use_reloader=False)
