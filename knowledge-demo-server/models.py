from flask_sqlalchemy import SQLAlchemy
from datetime import datetime

db = SQLAlchemy()


class UserInfo(db.Model):
    """
    用户信息表
    """
    id = db.Column(db.Integer, primary_key=True)
    account = db.Column(db.String(255))
    password = db.Column(db.String(255))
    name = db.Column(db.String(255))
    desc = db.Column(db.String(255))
    age = db.Column(db.String(255))
    phone_num = db.Column(db.String(255))
    email = db.Column(db.String(255))
    school = db.Column(db.String(255))
    major = db.Column(db.String(255))
    role = db.Column(db.String(50), default='user')

    def to_dict(self):
        return {
            'id': self.id,
            'account': self.account,
            'name': self.name,
            'password': self.password,
            'desc': self.desc,
            'age': self.age,
            'phone_num': self.phone_num,
            'email': self.email,
            'school': self.school,
            'major': self.major,
            'role': self.role or 'user',
            'is_admin': (self.role == 'admin') or (self.id == 1)
        }


class ChatRecord(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer)
    question = db.Column(db.Text)
    answer = db.Column(db.Text)
    create_time = db.Column(db.DateTime, default=datetime.now)

    def to_dict(self):
        return {
            'id': self.id,
            'user_id': self.user_id,
            'question': self.question,
            'answer': self.answer,
            'create_time': self.create_time.strftime('%Y-%m-%d %H:%M:%S') if self.create_time else ''
        }


class RecommendRecord(db.Model):
    """
    推荐记录表
    """
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer)
    movie_name = db.Column(db.String(255))
    recommend_movies = db.Column(db.Text)
    create_time = db.Column(db.DateTime, default=datetime.now)

    def to_dict(self):
        return {
            'id': self.id,
            'user_id': self.user_id,
            'movie_name': self.movie_name,
            'recommend_movies': self.recommend_movies,
            'create_time': self.create_time.strftime('%Y-%m-%d %H:%M:%S') if self.create_time else ''
        }


class MovieComment(db.Model):
    """
    电影评论表
    """
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer)
    user_name = db.Column(db.String(255))
    movie_name = db.Column(db.String(255), index=True)
    content = db.Column(db.Text)
    create_time = db.Column(db.DateTime, default=datetime.now)

    def to_dict(self):
        return {
            'id': self.id,
            'user_id': self.user_id,
            'user_name': self.user_name,
            'movie_name': self.movie_name,
            'content': self.content,
            'create_time': self.create_time.strftime('%Y-%m-%d %H:%M:%S') if self.create_time else ''
        }
