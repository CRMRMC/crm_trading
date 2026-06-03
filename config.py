import os

class Config:
    SECRET_KEY = 'votre_cle_secrete_ici_123456789'
    SQLALCHEMY_DATABASE_URI = 'sqlite:///crm_trading.db'
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    
    UPLOAD_FOLDER_ORDERS = 'uploads/order_files'
    UPLOAD_FOLDER_PROFORMATS = 'uploads/proformats'
    MAX_CONTENT_LENGTH = 16 * 1024 * 1024
    
    ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'pdf'}
