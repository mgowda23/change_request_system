from datetime import datetime
from flask import Blueprint, render_template, redirect, url_for, flash, request
from flask_login import login_user, logout_user, login_required, current_user
from app.models import db, User, ChangeRequest, Approval, Comment
from app.forms import LoginForm, RegistrationForm, ChangeRequestForm, ApprovalForm, CommentForm

bp = Blueprint('main', __name__)

# ============== Authentication Routes ==============

@bp.route('/')
@bp.route('/index')
def index():
    """Home page"""
    if current_user.is_authenticated:
        return redirect(url_for('main.dashboard'))
    return redirect(url_for('main.login'))


@bp.route('/login', methods=['GET', 'POST'])
def login():
    """User login"""
    if current_user.is_authenticated:
        return redirect(url_for('main.dashboard'))
    
    form = LoginForm()
    if form.validate_on_submit():
        user = User.query.filter_by(username=form.username.data).first()
        if user and user.check_password(form.password.data):
            login_user(user)
            next_page = request.args.get('next')
            flash(f'Welcome back, {user.username}!', 'success')
            return redirect(next_page) if next_page else redirect(url_for('main.dashboard'))
        else:
            flash('Invalid username or password', 'danger')
    
    return render_template('login.html', title='Login', form=form)


@bp.route('/register', methods=['GET', 'POST'])
def register():
    """User registration"""
    if current_user.is_authenticated:
        return redirect(url_for('main.dashboard'))
    
    form = RegistrationForm()
    if form.validate_on_submit():
        user = User(
            username=form.username.data,
            email=form.email.data,
            role=form.role.data,
            department=form.department.data
        )
        user.set_password(form.password.data)
        db.session.add(user)
        db.session.commit()
        flash('Registration successful! Please log in.', 'success')
        return redirect(url_for('main.login'))
    
    return render_template('register.html', title='Register', form=form)


@bp.route('/logout')
@login_required
def logout():
    """User logout"""
    logout_user()
    flash('You have been logged out.', 'info')
    return redirect(url_for('main.login'))


# ============== Dashboard & Overview ==============

@bp.route('/dashboard')
@login_required
def dashboard():
    """Main dashboard with role-based view"""
    # Get statistics
    if current_user.role == 'admin':
        total_crs = ChangeRequest.query.count()
        pending_crs = ChangeRequest.query.filter_by(status='Submitted').count()
        approved_crs = ChangeRequest.query.filter_by(status='Approved').count()
        rejected_crs = ChangeRequest.query.filter_by(status='Rejected').count()
        
        recent_crs = ChangeRequest.query.order_by(ChangeRequest.created_at.desc()).limit(5).all()
        
    elif current_user.role == 'approver':
        # Show pending approvals for this approver
        pending_approvals = Approval.query.filter_by(
            approver_id=current_user.id,
            status='Pending'
        ).all()
        
        total_crs = len(pending_approvals)
        pending_crs = total_crs
        approved_crs = Approval.query.filter_by(approver_id=current_user.id, status='Approved').count()
        rejected_crs = Approval.query.filter_by(approver_id=current_user.id, status='Rejected').count()
        
        recent_crs = [approval.change_request for approval in pending_approvals[:5]]
        
    else:  # requester
        total_crs = ChangeRequest.query.filter_by(requester_id=current_user.id).count()
        pending_crs = ChangeRequest.query.filter_by(requester_id=current_user.id, status='Submitted').count()
        approved_crs = ChangeRequest.query.filter_by(requester_id=current_user.id, status='Approved').count()
        rejected_crs = ChangeRequest.query.filter_by(requester_id=current_user.id, status='Rejected').count()
        
        recent_crs = ChangeRequest.query.filter_by(requester_id=current_user.id).order_by(
            ChangeRequest.created_at.desc()
        ).limit(5).all()
    
    stats = {
        'total': total_crs,
        'pending': pending_crs,
        'approved': approved_crs,
        'rejected': rejected_crs
    }
    
    return render_template('dashboard.html', title='Dashboard', stats=stats, recent_crs=recent_crs)


# ============== Change Request Management ==============

@bp.route('/change-requests')
@login_required
def change_requests():
    """List all change requests based on user role"""
    if current_user.role == 'admin':
        crs = ChangeRequest.query.order_by(ChangeRequest.created_at.desc()).all()
    elif current_user.role == 'approver':
        # Get CRs that need this approver's action
        pending_approval_ids = [a.change_request_id for a in Approval.query.filter_by(
            approver_id=current_user.id,
            status='Pending'
        ).all()]
        crs = ChangeRequest.query.filter(ChangeRequest.id.in_(pending_approval_ids)).all()
    else:
        crs = ChangeRequest.query.filter_by(requester_id=current_user.id).order_by(
            ChangeRequest.created_at.desc()
        ).all()
    
    return render_template('change_requests.html', title='Change Requests', crs=crs)


@bp.route('/change-request/new', methods=['GET', 'POST'])
@login_required
def new_change_request():
    """Create new change request"""
    form = ChangeRequestForm()
    
    if form.validate_on_submit():
        # Generate CR number
        last_cr = ChangeRequest.query.order_by(ChangeRequest.id.desc()).first()
        cr_number = f"CR-{datetime.now().year}-{(last_cr.id + 1 if last_cr else 1):04d}"
        
        cr = ChangeRequest(
            cr_number=cr_number,
            title=form.title.data,
            description=form.description.data,
            category=form.category.data,
            priority=form.priority.data,
            impact=form.impact.data,
            business_justification=form.business_justification.data,
            requester_id=current_user.id,
            status='Draft'
        )
        
        # Check which button was pressed
        if 'submit_for_approval' in request.form:
            cr.status = 'Submitted'
            cr.submitted_at = datetime.utcnow()
            
            # Create approval workflow (simplified: just one approval level)
            # In real scenario, this would be based on CR priority/impact
            approvers = User.query.filter_by(role='approver').all()
            if approvers:
                for i, approver in enumerate(approvers[:1], 1):  # Just first approver for demo
                    approval = Approval(
                        change_request=cr,
                        approver_id=approver.id,
                        approval_level=i
                    )
                    db.session.add(approval)
        
        db.session.add(cr)
        db.session.commit()
        
        if cr.status == 'Submitted':
            flash(f'Change Request {cr.cr_number} submitted for approval!', 'success')
        else:
            flash(f'Change Request {cr.cr_number} saved as draft.', 'info')
        
        return redirect(url_for('main.view_change_request', cr_id=cr.id))
    
    return render_template('change_request_form.html', title='New Change Request', form=form, mode='new')


@bp.route('/change-request/<int:cr_id>')
@login_required
def view_change_request(cr_id):
    """View change request details"""
    cr = ChangeRequest.query.get_or_404(cr_id)
    
    # Check access permissions
    if current_user.role not in ['admin', 'approver'] and cr.requester_id != current_user.id:
        flash('You do not have permission to view this change request.', 'danger')
        return redirect(url_for('main.dashboard'))
    
    # Get user's pending approval if any
    user_approval = None
    if current_user.role == 'approver':
        user_approval = Approval.query.filter_by(
            change_request_id=cr.id,
            approver_id=current_user.id
        ).first()
    
    comment_form = CommentForm()
    approval_form = ApprovalForm()
    
    return render_template('view_change_request.html', 
                         title=f'CR: {cr.cr_number}', 
                         cr=cr,
                         user_approval=user_approval,
                         comment_form=comment_form,
                         approval_form=approval_form)


@bp.route('/change-request/<int:cr_id>/edit', methods=['GET', 'POST'])
@login_required
def edit_change_request(cr_id):
    """Edit change request (only if in Draft status)"""
    cr = ChangeRequest.query.get_or_404(cr_id)
    
    # Only requester can edit and only if it's in Draft
    if cr.requester_id != current_user.id:
        flash('You do not have permission to edit this change request.', 'danger')
        return redirect(url_for('main.view_change_request', cr_id=cr.id))
    
    if cr.status != 'Draft':
        flash('Only draft change requests can be edited.', 'warning')
        return redirect(url_for('main.view_change_request', cr_id=cr.id))
    
    form = ChangeRequestForm()
    
    if form.validate_on_submit():
        cr.title = form.title.data
        cr.description = form.description.data
        cr.category = form.category.data
        cr.priority = form.priority.data
        cr.impact = form.impact.data
        cr.business_justification = form.business_justification.data
        cr.updated_at = datetime.utcnow()
        
        if 'submit_for_approval' in request.form:
            cr.status = 'Submitted'
            cr.submitted_at = datetime.utcnow()
            
            # Create approval workflow
            approvers = User.query.filter_by(role='approver').all()
            if approvers:
                for i, approver in enumerate(approvers[:1], 1):
                    approval = Approval(
                        change_request=cr,
                        approver_id=approver.id,
                        approval_level=i
                    )
                    db.session.add(approval)
        
        db.session.commit()
        flash(f'Change Request {cr.cr_number} updated successfully!', 'success')
        return redirect(url_for('main.view_change_request', cr_id=cr.id))
    
    elif request.method == 'GET':
        # Populate form with existing data
        form.title.data = cr.title
        form.description.data = cr.description
        form.category.data = cr.category
        form.priority.data = cr.priority
        form.impact.data = cr.impact
        form.business_justification.data = cr.business_justification
    
    return render_template('change_request_form.html', title='Edit Change Request', form=form, mode='edit', cr=cr)


# ============== Approval Workflow ==============

@bp.route('/change-request/<int:cr_id>/approve', methods=['POST'])
@login_required
def approve_change_request(cr_id):
    """Approve or reject a change request"""
    if current_user.role not in ['approver', 'admin']:
        flash('You do not have permission to approve change requests.', 'danger')
        return redirect(url_for('main.dashboard'))
    
    cr = ChangeRequest.query.get_or_404(cr_id)
    form = ApprovalForm()
    
    if form.validate_on_submit():
        # Find user's approval record
        approval = Approval.query.filter_by(
            change_request_id=cr.id,
            approver_id=current_user.id,
            status='Pending'
        ).first()
        
        if not approval:
            flash('No pending approval found for this change request.', 'warning')
            return redirect(url_for('main.view_change_request', cr_id=cr.id))
        
        # Update approval
        if 'approve' in request.form:
            approval.status = 'Approved'
            approval.comments = form.comments.data
            approval.reviewed_at = datetime.utcnow()
            
            # Check if all approvals are complete
            all_approvals = Approval.query.filter_by(change_request_id=cr.id).all()
            if all(a.status == 'Approved' for a in all_approvals):
                cr.status = 'Approved'
                flash(f'Change Request {cr.cr_number} has been approved!', 'success')
            else:
                cr.status = 'Under Review'
                flash(f'Your approval for {cr.cr_number} has been recorded.', 'success')
                
        elif 'reject' in request.form:
            approval.status = 'Rejected'
            approval.comments = form.comments.data
            approval.reviewed_at = datetime.utcnow()
            cr.status = 'Rejected'
            flash(f'Change Request {cr.cr_number} has been rejected.', 'info')
        
        db.session.commit()
    
    return redirect(url_for('main.view_change_request', cr_id=cr.id))


# ============== Comments ==============

@bp.route('/change-request/<int:cr_id>/comment', methods=['POST'])
@login_required
def add_comment(cr_id):
    """Add comment to change request"""
    cr = ChangeRequest.query.get_or_404(cr_id)
    form = CommentForm()
    
    if form.validate_on_submit():
        comment = Comment(
            change_request_id=cr.id,
            user_id=current_user.id,
            content=form.content.data
        )
        db.session.add(comment)
        db.session.commit()
        flash('Comment added successfully!', 'success')
    
    return redirect(url_for('main.view_change_request', cr_id=cr.id))


# ============== Admin Functions ==============

@bp.route('/users')
@login_required
def users():
    """List all users (admin only)"""
    if current_user.role != 'admin':
        flash('Admin access required.', 'danger')
        return redirect(url_for('main.dashboard'))
    
    all_users = User.query.order_by(User.created_at.desc()).all()
    return render_template('users.html', title='Users', users=all_users)
