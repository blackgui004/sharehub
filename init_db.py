"""数据库初始化脚本"""
from app import app
from models import db, User

def init_database():
    with app.app_context():
        db.create_all()

        # 创建默认管理员账号
        if not User.query.filter_by(username='admin').first():
            admin = User(username='admin', email='admin@example.com')
            admin.set_password('admin123')
            db.session.add(admin)
            db.session.commit()
            print('默认管理员账号已创建: admin / admin123')
        else:
            print('管理员账号已存在')

        print('数据库初始化完成!')

if __name__ == '__main__':
    init_database()
