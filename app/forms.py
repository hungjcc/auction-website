from flask_wtf import FlaskForm
from wtforms import StringField, PasswordField, TextAreaField, FloatField, DateTimeField, SubmitField
from wtforms.validators import DataRequired, Email, Length, NumberRange

class LoginForm(FlaskForm):
    username = StringField('Username', validators=[DataRequired()])
    password = PasswordField('Password', validators=[DataRequired()])
    submit = SubmitField('Login')

class RegisterForm(FlaskForm):
    username = StringField('Username', validators=[DataRequired(), Length(min=3, max=80)])
    email = StringField('Email', validators=[DataRequired(), Email()])
    password = PasswordField('Password', validators=[DataRequired(), Length(min=6)])
    submit = SubmitField('Register')

class AuctionForm(FlaskForm):
    title = StringField('Item Title', validators=[DataRequired(), Length(max=200)])
    description = TextAreaField('Description', validators=[DataRequired()])
    starting_price = FloatField('Starting Price', validators=[DataRequired(), NumberRange(min=0)])
    image_url = StringField('Image URL')
    end_time = DateTimeField('End Time', format='%Y-%m-%d %H:%M', validators=[DataRequired()])
    submit = SubmitField('Create Auction')

class BidForm(FlaskForm):
    amount = FloatField('Bid Amount', validators=[DataRequired(), NumberRange(min=0)])
    submit = SubmitField('Place Bid')