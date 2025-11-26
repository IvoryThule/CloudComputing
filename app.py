from flask import Flask, render_template, request, jsonify, redirect, url_for
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime
import os
import socket
from urllib.parse import quote_plus
import logging
import time

app = Flask(__name__)

# 配置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# 数据库配置
db_host = os.getenv('DB_HOST', 'localhost')
db_user = os.getenv('DB_USER', 'root')
db_password = os.getenv('DB_PASSWORD', 'password')
db_name = os.getenv('DB_NAME', 'webapp_db')

# 对密码进行URL编码以处理特殊字符
encoded_password = quote_plus(db_password)
app.config['SQLALCHEMY_DATABASE_URI'] = f'mysql+pymysql://{db_user}:{encoded_password}@{db_host}/{db_name}'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)

# 数据模型
class Task(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text)
    status = db.Column(db.String(20), default='pending')
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    def to_dict(self):
        return {
            'id': self.id,
            'title': self.title,
            'description': self.description,
            'status': self.status,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None
        }

# 初始化数据库表
def init_db():
    """初始化数据库表，带重试机制"""
    max_retries = 10
    retry_count = 0
    
    while retry_count < max_retries:
        try:
            with app.app_context():
                db.create_all()
                logger.info("数据库表创建成功")
                return True
        except Exception as e:
            retry_count += 1
            logger.warning(f"数据库连接失败 (尝试 {retry_count}/{max_retries}): {str(e)}")
            if retry_count < max_retries:
                time.sleep(2)
            else:
                logger.error(f"数据库初始化失败: {str(e)}")
                return False

# 在应用启动时初始化数据库（使用Flask的before_first_request已废弃，改用这个方式）
_db_initialized = False

@app.before_request
def ensure_db_initialized():
    """确保数据库已初始化"""
    global _db_initialized
    if _db_initialized:
        return
    
    try:
        # 尝试查询表，如果不存在会抛出异常
        from sqlalchemy import text
        with app.app_context():
            db.session.execute(text('SELECT 1 FROM task LIMIT 1'))
            _db_initialized = True
    except Exception:
        # 表不存在，创建表
        try:
            with app.app_context():
                logger.info("检测到表不存在，开始创建...")
                db.create_all()
                logger.info("数据库表创建完成")
                _db_initialized = True
        except Exception as e:
            logger.error(f"数据库表创建失败: {str(e)}")

# 在模块加载时尝试初始化数据库
try:
    init_db()
except Exception as e:
    logger.warning(f"初始数据库初始化失败，将在首次请求时重试: {str(e)}")

# 路由
@app.route('/')
def index():
    hostname = socket.gethostname()
    return render_template('index.html', hostname=hostname)

@app.route('/api/tasks', methods=['GET'])
def get_tasks():
    try:
        tasks = Task.query.all()
        return jsonify([task.to_dict() for task in tasks])
    except Exception as e:
        logger.error(f"获取任务列表失败: {str(e)}", exc_info=True)
        return jsonify({'error': f'获取任务失败: {str(e)}'}), 500

@app.route('/api/tasks', methods=['POST'])
def create_task():
    try:
        data = request.json
        if not data or not data.get('title'):
            return jsonify({'error': '任务标题不能为空'}), 400
        
        task = Task(
            title=data.get('title'),
            description=data.get('description', ''),
            status=data.get('status', 'pending')
        )
        db.session.add(task)
        db.session.commit()
        logger.info(f"创建任务成功: {task.id}")
        return jsonify(task.to_dict()), 201
    except Exception as e:
        db.session.rollback()
        logger.error(f"创建任务失败: {str(e)}", exc_info=True)
        return jsonify({'error': f'创建任务失败: {str(e)}'}), 500

@app.route('/api/tasks/<int:task_id>', methods=['PUT'])
def update_task(task_id):
    try:
        task = Task.query.get_or_404(task_id)
        data = request.json
        task.title = data.get('title', task.title)
        task.description = data.get('description', task.description)
        task.status = data.get('status', task.status)
        task.updated_at = datetime.utcnow()
        db.session.commit()
        logger.info(f"更新任务成功: {task_id}")
        return jsonify(task.to_dict())
    except Exception as e:
        db.session.rollback()
        logger.error(f"更新任务失败: {str(e)}", exc_info=True)
        return jsonify({'error': f'更新任务失败: {str(e)}'}), 500

@app.route('/api/tasks/<int:task_id>', methods=['DELETE'])
def delete_task(task_id):
    try:
        task = Task.query.get_or_404(task_id)
        db.session.delete(task)
        db.session.commit()
        logger.info(f"删除任务成功: {task_id}")
        return jsonify({'message': 'Task deleted successfully'}), 200
    except Exception as e:
        db.session.rollback()
        logger.error(f"删除任务失败: {str(e)}", exc_info=True)
        return jsonify({'error': f'删除任务失败: {str(e)}'}), 500

@app.route('/api/health', methods=['GET'])
def health_check():
    try:
        from sqlalchemy import text
        db.session.execute(text('SELECT 1'))
        db_status = 'healthy'
    except Exception as e:
        db_status = f'unhealthy: {str(e)}'
        logger.error(f"健康检查失败: {str(e)}")
    
    return jsonify({
        'status': 'ok',
        'hostname': socket.gethostname(),
        'database': db_status
    })

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
    app.run(host='0.0.0.0', port=5000, debug=False)

