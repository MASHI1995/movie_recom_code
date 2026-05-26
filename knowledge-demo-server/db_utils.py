from flask import jsonify
import json
from sqlalchemy import inspect, text

from models import db, UserInfo, ChatRecord, RecommendRecord, MovieComment


class DbUtil:

    @staticmethod
    def init_app(app):
        """初始化数据库连接"""
        db.init_app(app)
        with app.app_context():
            db.create_all()
            DbUtil.ensure_schema()

    @staticmethod
    def ensure_schema():
        """兼容旧数据库结构，补充新增字段和表"""
        inspector = inspect(db.engine)
        table_names = inspector.get_table_names()

        if 'user_info' in table_names:
            user_columns = [column['name'] for column in inspector.get_columns('user_info')]
            if 'role' not in user_columns:
                db.session.execute(text("ALTER TABLE user_info ADD COLUMN role VARCHAR(50) DEFAULT 'user'"))
                db.session.commit()
            if 'email' not in user_columns:
                db.session.execute(text("ALTER TABLE user_info ADD COLUMN email VARCHAR(255)"))
                db.session.commit()

        if 'movie_comment' not in table_names:
            MovieComment.__table__.create(bind=db.engine)

        db.session.execute(text("UPDATE user_info SET role = 'admin' WHERE account = 'admin' OR id = 1"))
        db.session.execute(text("UPDATE user_info SET role = 'user' WHERE role IS NULL OR role = ''"))
        db.session.commit()

    def authentication(self, params):
        return UserInfo.query.filter(UserInfo.account == params.get("account"),
                                     UserInfo.password == params.get("password")).first()

    def find_user(self, id):
        user = UserInfo.query.get(id)
        return user.to_dict() if user else {}

    def is_admin(self, user_id):
        user = UserInfo.query.get(user_id)
        return bool(user and ((user.role == 'admin') or (user.id == 1)))

    def add_user(self, data):
        exists = UserInfo.query.filter(UserInfo.account == data.get("account")).all()
        if exists:
            return jsonify({
                "code": 500,
                "msg": "用户账号已存在"
            })
        payload = dict(data)
        if not payload.get('role'):
            payload['role'] = 'admin' if payload.get('account') == 'admin' else 'user'

        params = UserInfo(**payload)
        db.session.add(params)
        db.session.commit()
        return jsonify({
            "code": 200,
        })


    def forgot_password(self, data):
        payload = dict(data or {})
        account = (payload.get('account') or '').strip()
        email = (payload.get('email') or '').strip()
        new_password = (payload.get('new_password') or '').strip()
        confirm_password = (payload.get('confirm_password') or '').strip()

        if not account:
            return False, '请输入账号'
        if not email:
            return False, '请输入注册邮箱'
        if not new_password:
            return False, '请输入新密码'
        if len(new_password) < 6:
            return False, '新密码长度不能少于6位'
        if new_password != confirm_password:
            return False, '两次输入的新密码不一致'

        user = UserInfo.query.filter(UserInfo.account == account).first()
        if not user:
            return False, '账号不存在'
        if not user.email:
            return False, '该账号未绑定邮箱，无法找回密码'
        if (user.email or '').strip().lower() != email.lower():
            return False, '账号与邮箱不匹配'

        user.password = new_password
        db.session.commit()
        return True, '密码重置成功，请使用新密码登录'

    def change_password(self, operator_id, data):
        if not operator_id:
            return False, '未登录或登录已失效'

        payload = dict(data or {})
        old_password = (payload.get('old_password') or '').strip()
        new_password = (payload.get('new_password') or '').strip()
        confirm_password = (payload.get('confirm_password') or '').strip()

        if not old_password:
            return False, '请输入原密码'
        if not new_password:
            return False, '请输入新密码'
        if len(new_password) < 6:
            return False, '新密码长度不能少于6位'
        if new_password != confirm_password:
            return False, '两次输入的新密码不一致'

        user = UserInfo.query.get(operator_id)
        if not user:
            return False, '用户不存在'
        if user.password != old_password:
            return False, '原密码输入错误'
        if old_password == new_password:
            return False, '新密码不能与原密码相同'

        user.password = new_password
        db.session.commit()
        return True, '密码修改成功'

    def update_user(self, operator_id, data):
        """
        修改用户信息
        1. 默认只允许用户修改自己的资料
        2. 过滤掉 is_admin 这类不存在于数据表的字段，避免更新时报错
        3. 管理员也允许修改自己的资料
        """
        if not operator_id:
            return False, '未登录或登录已失效', None

        operator = UserInfo.query.get(operator_id)
        if not operator:
            return False, '当前用户不存在', None

        payload = dict(data or {})
        target_id = payload.get('id') or operator_id
        try:
            target_id = int(target_id)
        except (TypeError, ValueError):
            return False, '用户ID不正确', None

        target_user = UserInfo.query.get(target_id)
        if not target_user:
            return False, '用户不存在', None

        if target_id != operator.id and not self.is_admin(operator_id):
            return False, '只能修改自己的信息', None

        editable_fields = ['name', 'desc', 'age', 'phone_num', 'email', 'school', 'major']
        update_data = {}
        for field in editable_fields:
            if field in payload:
                update_data[field] = payload.get(field)

        # 管理员如需调整角色，仅允许修改其他用户的角色，避免误把自己降权后无法管理
        if self.is_admin(operator_id) and target_id != operator.id:
            role = payload.get('role')
            if role in ('admin', 'user'):
                update_data['role'] = role

        if not update_data:
            return False, '没有可更新的内容', None

        db.session.query(UserInfo).filter(UserInfo.id == target_id).update(update_data)
        db.session.commit()
        return True, '保存成功', self.find_user(target_id)

    def add_chat_record(self, user_id, question, answer):
        """
        添加问答记录
        """
        record = ChatRecord(user_id=user_id, question=question, answer=answer)
        db.session.add(record)
        db.session.commit()
        return record.id

    def get_chat_records(self, user_id, page=1, limit=10):
        """
        获取问答记录
        """
        query = ChatRecord.query.filter(ChatRecord.user_id == user_id)
        total = query.count()
        records = query.order_by(ChatRecord.create_time.desc()).offset((page - 1) * limit).limit(limit).all()
        return {
            'total': total,
            'list': [r.to_dict() for r in records]
        }

    def add_recommend_record(self, user_id, movie_name, recommend_movies):
        """
        添加推荐记录
        """
        record = RecommendRecord(
            user_id=user_id,
            movie_name=movie_name,
            recommend_movies=json.dumps(recommend_movies, ensure_ascii=False) if isinstance(recommend_movies, list) else recommend_movies
        )
        db.session.add(record)
        db.session.commit()
        return record.id

    def get_recommend_records(self, user_id, page=1, limit=10):
        """
        获取推荐记录
        """
        query = RecommendRecord.query.filter(RecommendRecord.user_id == user_id)
        total = query.count()
        records = query.order_by(RecommendRecord.create_time.desc()).offset((page - 1) * limit).limit(limit).all()
        return {
            'total': total,
            'list': [r.to_dict() for r in records]
        }

    def find_all_users(self):
        users = UserInfo.query.order_by(UserInfo.id.asc()).all()
        return [user.to_dict() for user in users]

    def delete_user(self, operator_id, target_id):
        """
        管理员删除用户，同时删除其评论、聊天记录、推荐记录
        """
        if not self.is_admin(operator_id):
            return False, '只有管理员可以删除用户'

        if not target_id:
            return False, '缺少用户ID'

        user = UserInfo.query.get(target_id)
        if not user:
            return False, '用户不存在'

        if (user.role == 'admin') or (user.id == 1):
            return False, '管理员账号不允许删除'

        MovieComment.query.filter(MovieComment.user_id == target_id).delete()
        ChatRecord.query.filter(ChatRecord.user_id == target_id).delete()
        RecommendRecord.query.filter(RecommendRecord.user_id == target_id).delete()
        UserInfo.query.filter(UserInfo.id == target_id).delete()
        db.session.commit()
        return True, '删除成功'

    def add_comment(self, user_id, movie_name, content):
        user = UserInfo.query.get(user_id)
        if not user:
            return False, '用户不存在', None

        movie_name = (movie_name or '').strip()
        content = (content or '').strip()

        if not movie_name:
            return False, '电影名称不能为空', None
        if not content:
            return False, '评论内容不能为空', None
        if len(content) > 500:
            return False, '评论内容不能超过500字', None

        comment = MovieComment(
            user_id=user_id,
            user_name=user.name or user.account or f'用户{user.id}',
            movie_name=movie_name,
            content=content
        )
        db.session.add(comment)
        db.session.commit()
        return True, '评论成功', comment.to_dict()

    def get_comments(self, movie_name):
        movie_name = (movie_name or '').strip()
        query = MovieComment.query
        if movie_name:
            query = query.filter(MovieComment.movie_name == movie_name)
        comments = query.order_by(MovieComment.create_time.desc(), MovieComment.id.desc()).all()

        result = []
        for comment in comments:
            item = comment.to_dict()
            user = UserInfo.query.get(comment.user_id) if comment.user_id else None
            item['role'] = user.role if user and user.role else 'user'
            item['is_admin'] = bool(user and ((user.role == 'admin') or (user.id == 1)))
            result.append(item)
        return result

    def delete_comment(self, operator_id, comment_id):
        if not self.is_admin(operator_id):
            return False, '只有管理员可以删除评论'

        comment = MovieComment.query.get(comment_id)
        if not comment:
            return False, '评论不存在'

        db.session.delete(comment)
        db.session.commit()
        return True, '删除评论成功'
