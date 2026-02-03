from flask_wtf import FlaskForm
from wtforms import StringField, PasswordField, TextAreaField, SelectField, SubmitField
from wtforms.validators import DataRequired, Email, EqualTo, Length, ValidationError
from app.models import User

class LoginForm(FlaskForm):
    """User login form"""
    username = StringField('Username', validators=[DataRequired()])
    password = PasswordField('Password', validators=[DataRequired()])
    submit = SubmitField('Login')


class RegistrationForm(FlaskForm):
    """User registration form"""
    username = StringField('Username', validators=[DataRequired(), Length(min=3, max=80)])
    email = StringField('Email', validators=[DataRequired(), Email()])
    password = PasswordField('Password', validators=[DataRequired(), Length(min=6)])
    password2 = PasswordField('Confirm Password', validators=[DataRequired(), EqualTo('password')])
    department = StringField('Department', validators=[DataRequired()])
    role = SelectField('Role', choices=[
        ('requester', 'Requester'),
        ('approver', 'Approver'),
        ('admin', 'Admin')
    ], validators=[DataRequired()])
    submit = SubmitField('Register')
    
    def validate_username(self, username):
        user = User.query.filter_by(username=username.data).first()
        if user:
            raise ValidationError('Username already exists. Please choose a different one.')
    
    def validate_email(self, email):
        user = User.query.filter_by(email=email.data).first()
        if user:
            raise ValidationError('Email already registered. Please use a different one.')


class ChangeRequestForm(FlaskForm):
    """Form for creating/editing change requests"""
    title = StringField('Title', validators=[DataRequired(), Length(min=5, max=200)])
    description = TextAreaField('Description', validators=[DataRequired(), Length(min=20)])
    category = SelectField('Category', choices=[
        ('System', 'System Change'),
        ('Process', 'Process Change'),
        ('Configuration', 'Configuration Change'),
        ('Documentation', 'Documentation Change'),
        ('Integration', 'Integration Change')
    ], validators=[DataRequired()])
    priority = SelectField('Priority', choices=[
        ('Low', 'Low'),
        ('Medium', 'Medium'),
        ('High', 'High'),
        ('Critical', 'Critical')
    ], validators=[DataRequired()])
    impact = SelectField('Impact', choices=[
        ('Low', 'Low'),
        ('Medium', 'Medium'),
        ('High', 'High')
    ], validators=[DataRequired()])
    business_justification = TextAreaField('Business Justification', validators=[DataRequired()])
    submit = SubmitField('Save Draft')
    submit_for_approval = SubmitField('Submit for Approval')


class ApprovalForm(FlaskForm):
    """Form for approving/rejecting change requests"""
    comments = TextAreaField('Comments', validators=[Length(max=500)])
    approve = SubmitField('Approve')
    reject = SubmitField('Reject')


class CommentForm(FlaskForm):
    """Form for adding comments to change requests"""
    content = TextAreaField('Comment', validators=[DataRequired(), Length(min=5, max=1000)])
    submit = SubmitField('Add Comment')
