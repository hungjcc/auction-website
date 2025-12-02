from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager

# 创建扩展实例
db = SQLAlchemy()
login_manager = LoginManager()

def create_app():
    # 创建 Flask 应用实例
    app = Flask(__name__)
    
    # 配置应用
    app.config['SECRET_KEY'] = 'your-secret-key-change-this-in-production'
    app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///auction.db'
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
    
    # 初始化扩展
    db.init_app(app)
    login_manager.init_app(app)
    
    # 配置登录管理器
    login_manager.login_view = 'main.login'
    login_manager.login_message = 'Please log in to access this page.'
    login_manager.login_message_category = 'info'
    
    # 注册蓝图
    from app.routes import bp
    app.register_blueprint(bp)
    
    return app