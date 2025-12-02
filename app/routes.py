from flask import Blueprint, render_template, redirect, url_for, flash, request
from flask_login import login_user, logout_user, login_required, current_user
from app import db
from app.models import User, Auction, Bid
from app.forms import LoginForm, RegisterForm, AuctionForm, BidForm
from datetime import datetime

bp = Blueprint('main', __name__)

@bp.route('/')
def index():
    """首页 - 显示所有活跃的拍卖"""
    auctions = Auction.query.filter_by(is_active=True).order_by(Auction.created_at.desc()).all()
    return render_template('index.html', auctions=auctions)

@bp.route('/register', methods=['GET', 'POST'])
def register():
    """用户注册"""
    if current_user.is_authenticated:
        return redirect(url_for('main.index'))
    
    form = RegisterForm()
    if form.validate_on_submit():
        # 检查用户名是否已存在
        existing_user = User.query.filter_by(username=form.username.data).first()
        if existing_user:
            flash('Username already exists. Please choose a different one.', 'danger')
            return render_template('register.html', form=form)
        
        # 检查邮箱是否已存在
        existing_email = User.query.filter_by(email=form.email.data).first()
        if existing_email:
            flash('Email already registered. Please use a different one.', 'danger')
            return render_template('register.html', form=form)
        
        # 创建新用户
        user = User(
            username=form.username.data,
            email=form.email.data
        )
        user.set_password(form.password.data)
        
        db.session.add(user)
        db.session.commit()
        
        flash('Registration successful! You can now log in.', 'success')
        return redirect(url_for('main.login'))
    
    return render_template('register.html', form=form)

@bp.route('/login', methods=['GET', 'POST'])
def login():
    """用户登录"""
    if current_user.is_authenticated:
        return redirect(url_for('main.index'))
    
    form = LoginForm()
    if form.validate_on_submit():
        user = User.query.filter_by(username=form.username.data).first()
        
        if user and user.check_password(form.password.data):
            login_user(user)
            next_page = request.args.get('next')
            flash(f'Welcome back, {user.username}!', 'success')
            return redirect(next_page) if next_page else redirect(url_for('main.index'))
        else:
            flash('Invalid username or password.', 'danger')
    
    return render_template('login.html', form=form)

@bp.route('/logout')
@login_required
def logout():
    """用户登出"""
    logout_user()
    flash('You have been logged out.', 'info')
    return redirect(url_for('main.index'))

@bp.route('/create_auction', methods=['GET', 'POST'])
@login_required
def create_auction():
    """创建新拍卖"""
    form = AuctionForm()
    
    if form.validate_on_submit():
        # 设置默认图片如果用户没有提供
        image_url = form.image_url.data
        if not image_url:
            image_url = 'https://via.placeholder.com/400x300?text=No+Image'
        
        auction = Auction(
            title=form.title.data,
            description=form.description.data,
            starting_price=form.starting_price.data,
            current_price=form.starting_price.data,  # 初始当前价等于起拍价
            image_url=image_url,
            end_time=form.end_time.data,
            seller_id=current_user.id
        )
        
        db.session.add(auction)
        db.session.commit()
        
        flash('Auction created successfully!', 'success')
        return redirect(url_for('main.index'))
    
    return render_template('create_auction.html', form=form)

@bp.route('/auction/<int:auction_id>', methods=['GET', 'POST'])
def auction_detail(auction_id):
    """拍卖详情页面"""
    auction = Auction.query.get_or_404(auction_id)
    form = BidForm()
    
    # 检查拍卖是否已结束
    if auction.end_time < datetime.now():
        auction.is_active = False
        db.session.commit()
    
    if form.validate_on_submit():
        if not current_user.is_authenticated:
            flash('Please log in to place a bid.', 'warning')
            return redirect(url_for('main.login'))
        
        if current_user.id == auction.seller_id:
            flash('You cannot bid on your own auction.', 'warning')
            return render_template('auction_detail.html', auction=auction, form=form)
        
        if not auction.is_active:
            flash('This auction has ended.', 'warning')
            return render_template('auction_detail.html', auction=auction, form=form)
        
        bid_amount = form.amount.data
        
        if bid_amount <= auction.current_price:
            flash(f'Bid must be higher than current price (${auction.current_price}).', 'danger')
        else:
            # 创建新出价
            bid = Bid(
                amount=bid_amount,
                bidder_id=current_user.id,
                auction_id=auction.id
            )
            
            # 更新当前价格
            auction.current_price = bid_amount
            
            db.session.add(bid)
            db.session.commit()
            
            flash(f'Bid placed successfully! Current price: ${bid_amount}', 'success')
    
    return render_template('auction_detail.html', auction=auction, form=form)

@bp.route('/my_auctions')
@login_required
def my_auctions():
    """查看用户自己的拍卖"""
    user_auctions = Auction.query.filter_by(seller_id=current_user.id).order_by(Auction.created_at.desc()).all()
    return render_template('my_auctions.html', auctions=user_auctions)