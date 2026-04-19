import os
from flask import Flask, render_template, redirect, url_for, flash, request, send_from_directory, abort
from flask_login import LoginManager, login_user, logout_user, login_required, current_user
from werkzeug.utils import secure_filename
from config import Config
from models import db, User, Resource, Post, Comment
from forms import LoginForm, RegisterForm, ResourceForm, PostForm, CommentForm
from datetime import datetime

app = Flask(__name__)
app.config.from_object(Config)
db.init_app(app)

login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = 'login'
login_manager.login_message = '请先登录'

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in Config.ALLOWED_EXTENSIONS

# ============ 首页/资源列表 ============
@app.route('/')
def index():
    page = request.args.get('page', 1, type=int)
    per_page = 12
    pagination = Resource.query.order_by(Resource.created_at.desc()).paginate(
        page=page, per_page=per_page, error_out=False
    )
    resources = pagination.items
    return render_template('index.html', resources=resources, pagination=pagination)

# ============ 用户认证 ============
@app.route('/auth/login', methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        return redirect(url_for('index'))
    form = LoginForm()
    if form.validate_on_submit():
        user = User.query.filter_by(username=form.username.data).first()
        if user and user.check_password(form.password.data):
            login_user(user)
            flash('登录成功', 'success')
            next_page = request.args.get('next')
            return redirect(next_page) if next_page else redirect(url_for('index'))
        flash('用户名或密码错误', 'danger')
    return render_template('login.html', form=form)

@app.route('/auth/register', methods=['GET', 'POST'])
def register():
    if current_user.is_authenticated:
        return redirect(url_for('index'))
    form = RegisterForm()
    if form.validate_on_submit():
        user = User(username=form.username.data, email=form.email.data)
        user.set_password(form.password.data)
        db.session.add(user)
        db.session.commit()
        flash('注册成功，请登录', 'success')
        return redirect(url_for('login'))
    return render_template('register.html', form=form)

@app.route('/auth/logout')
@login_required
def logout():
    logout_user()
    flash('已退出登录', 'info')
    return redirect(url_for('index'))

# ============ 资源管理 ============
@app.route('/resources/upload', methods=['GET', 'POST'])
@login_required
def upload_resource():
    form = ResourceForm()
    if form.validate_on_submit():
        file = form.file.data
        if file and allowed_file(file.filename):
            filename = secure_filename(file.filename)
            timestamp = datetime.now().strftime('%Y%m%d%H%M%S')
            filename = f"{timestamp}_{filename}"
            file_path = os.path.join(app.config['UPLOAD_FOLDER'], filename)
            file.save(file_path)

            file_size = os.path.getsize(file_path)
            file_type = filename.rsplit('.', 1)[1].lower()

            resource = Resource(
                user_id=current_user.id,
                title=form.title.data,
                description=form.description.data,
                file_path=filename,
                file_size=file_size,
                file_type=file_type
            )
            db.session.add(resource)
            db.session.commit()
            flash('资源上传成功', 'success')
            return redirect(url_for('index'))
        flash('不支持的文件类型', 'danger')
    return render_template('resources/upload.html', form=form)

@app.route('/resources/<int:id>')
def resource_detail(id):
    resource = Resource.query.get_or_404(id)
    return render_template('resources/detail.html', resource=resource)

@app.route('/resources/<int:id>/download')
def download_resource(id):
    resource = Resource.query.get_or_404(id)
    resource.download_count += 1
    db.session.commit()
    return send_from_directory(
        app.config['UPLOAD_FOLDER'],
        resource.file_path,
        as_attachment=True,
        download_name=resource.title + '.' + resource.file_type
    )

@app.route('/resources/manage')
@login_required
def manage_resources():
    page = request.args.get('page', 1, type=int)
    per_page = 10
    pagination = Resource.query.filter_by(user_id=current_user.id).order_by(
        Resource.created_at.desc()
    ).paginate(page=page, per_page=per_page, error_out=False)
    resources = pagination.items
    return render_template('resources/manage.html', resources=resources, pagination=pagination)

@app.route('/resources/<int:id>/delete', methods=['POST'])
@login_required
def delete_resource(id):
    resource = Resource.query.get_or_404(id)
    if resource.user_id != current_user.id:
        abort(403)
    try:
        file_path = os.path.join(app.config['UPLOAD_FOLDER'], resource.file_path)
        if os.path.exists(file_path):
            os.remove(file_path)
    except Exception:
        pass
    db.session.delete(resource)
    db.session.commit()
    flash('资源已删除', 'success')
    return redirect(url_for('manage_resources'))

# ============ 社区功能 ============
@app.route('/community/')
def posts():
    page = request.args.get('page', 1, type=int)
    per_page = 15
    pagination = Post.query.order_by(Post.created_at.desc()).paginate(
        page=page, per_page=per_page, error_out=False
    )
    posts = pagination.items
    return render_template('community/posts.html', posts=posts, pagination=pagination)

@app.route('/community/create', methods=['GET', 'POST'])
@login_required
def create_post():
    form = PostForm()
    if form.validate_on_submit():
        post = Post(
            user_id=current_user.id,
            title=form.title.data,
            content=form.content.data
        )
        db.session.add(post)
        db.session.commit()
        flash('帖子发布成功', 'success')
        return redirect(url_for('posts'))
    return render_template('community/create_post.html', form=form)

@app.route('/community/<int:id>', methods=['GET', 'POST'])
def post_detail(id):
    post = Post.query.get_or_404(id)
    post.view_count += 1
    db.session.commit()

    form = CommentForm()
    if form.validate_on_submit():
        if not current_user.is_authenticated:
            flash('请先登录', 'warning')
            return redirect(url_for('login'))
        comment = Comment(
            post_id=post.id,
            user_id=current_user.id,
            content=form.content.data
        )
        db.session.add(comment)
        db.session.commit()
        flash('评论已发布', 'success')
        return redirect(url_for('post_detail', id=post.id))

    comments = Comment.query.filter_by(post_id=post.id, parent_id=None).order_by(Comment.created_at.desc()).all()
    return render_template('community/post_detail.html', post=post, comments=comments, form=form)

# ============ 用户页面 ============
@app.route('/user/<username>')
def user_profile(username):
    user = User.query.filter_by(username=username).first_or_404()
    resources = Resource.query.filter_by(user_id=user.id).order_by(Resource.created_at.desc()).limit(10).all()
    posts = Post.query.filter_by(user_id=user.id).order_by(Post.created_at.desc()).limit(10).all()
    return render_template('user_profile.html', user=user, resources=resources, posts=posts)

if __name__ == '__main__':
    import os
    port = int(os.environ.get('PORT', 5000))
    with app.app_context():
        db.create_all()
    app.run(debug=False, host='0.0.0.0', port=port)
