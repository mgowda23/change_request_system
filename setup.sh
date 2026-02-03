#!/bin/bash

echo "Setting up Change Request Management System..."

# Install dependencies
echo "Installing Python dependencies..."
pip install --break-system-packages Flask==3.0.0 Flask-SQLAlchemy==3.1.1 Flask-Login==0.6.3 Flask-WTF==1.2.1 WTForms==3.1.1 email-validator==2.1.0 python-dotenv==1.0.0 Werkzeug==3.0.1

echo "Setup complete!"
echo ""
echo "To run the application:"
echo "  python run.py"
echo ""
echo "Then visit: http://localhost:5000"
echo "Default login: admin / admin123"
