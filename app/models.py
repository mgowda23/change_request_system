from datetime import datetime
from flask_sqlalchemy import SQLAlchemy
from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash

db = SQLAlchemy()

class User(UserMixin, db.Model):
    """User model with role-based access control"""
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(255))
    role = db.Column(db.String(20), nullable=False, default='requester')  # requester, approver, admin
    department = db.Column(db.String(50))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Relationships
    change_requests = db.relationship('ChangeRequest', backref='requester', lazy=True, foreign_keys='ChangeRequest.requester_id')
    approvals = db.relationship('Approval', backref='approver', lazy=True)
    
    def set_password(self, password):
        self.password_hash = generate_password_hash(password)
    
    def check_password(self, password):
        return check_password_hash(self.password_hash, password)
    
    def __repr__(self):
        return f'<User {self.username}>'


class ChangeRequest(db.Model):
    """Change Request model representing workflow items"""
    id = db.Column(db.Integer, primary_key=True)
    cr_number = db.Column(db.String(20), unique=True, nullable=False)  # e.g., CR-2024-001
    title = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text, nullable=False)
    category = db.Column(db.String(50), nullable=False)  # System, Process, Configuration, etc.
    priority = db.Column(db.String(20), nullable=False)  # Low, Medium, High, Critical
    impact = db.Column(db.String(20), nullable=False)  # Low, Medium, High
    
    # Status tracking
    status = db.Column(db.String(30), nullable=False, default='Draft')  
    # Draft, Submitted, Under Review, Approved, Rejected, Implemented, Closed
    
    # Foreign keys
    requester_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    assigned_to_id = db.Column(db.Integer, db.ForeignKey('user.id'))
    
    # Timestamps
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    submitted_at = db.Column(db.DateTime)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    closed_at = db.Column(db.DateTime)
    
    # Additional fields
    business_justification = db.Column(db.Text)
    implementation_notes = db.Column(db.Text)
    
    # Relationships
    approvals = db.relationship('Approval', backref='change_request', lazy=True, cascade='all, delete-orphan')
    comments = db.relationship('Comment', backref='change_request', lazy=True, cascade='all, delete-orphan')
    
    def __repr__(self):
        return f'<ChangeRequest {self.cr_number}>'


class Approval(db.Model):
    """Approval tracking for multi-level approval hierarchy"""
    id = db.Column(db.Integer, primary_key=True)
    change_request_id = db.Column(db.Integer, db.ForeignKey('change_request.id'), nullable=False)
    approver_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    
    approval_level = db.Column(db.Integer, nullable=False)  # 1, 2, 3 for multi-level approval
    status = db.Column(db.String(20), nullable=False, default='Pending')  # Pending, Approved, Rejected
    comments = db.Column(db.Text)
    
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    reviewed_at = db.Column(db.DateTime)
    
    def __repr__(self):
        return f'<Approval CR-{self.change_request_id} Level-{self.approval_level}>'


class Comment(db.Model):
    """Comments/notes on change requests"""
    id = db.Column(db.Integer, primary_key=True)
    change_request_id = db.Column(db.Integer, db.ForeignKey('change_request.id'), nullable=False)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    
    content = db.Column(db.Text, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Relationship to user
    user = db.relationship('User', backref='comments')
    
    def __repr__(self):
        return f'<Comment on CR-{self.change_request_id}>'
