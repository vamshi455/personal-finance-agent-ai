"""
Configuration settings for Personal Finance Agent
Centralized configuration management
"""

import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

class Config:
    """Main configuration class"""
    
    # API Keys
    OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
    
    # Database settings
    DATABASE_PATH = os.getenv("DATABASE_PATH", "data/finance.db")
    BACKUP_DATABASE = os.getenv("BACKUP_DATABASE", "true").lower() == "true"
    
    # LangChain settings
    MODEL_NAME = os.getenv("MODEL_NAME", "gpt-3.5-turbo")
    TEMPERATURE = float(os.getenv("TEMPERATURE", "0.1"))
    MAX_TOKENS = int(os.getenv("MAX_TOKENS", "1000"))
    
    # Analysis settings
    ANOMALY_SENSITIVITY = float(os.getenv("ANOMALY_SENSITIVITY", "2.0"))
    DEFAULT_ANALYSIS_DAYS = int(os.getenv("DEFAULT_ANALYSIS_DAYS", "30"))
    TARGET_SAVINGS_RATE = float(os.getenv("TARGET_SAVINGS_RATE", "0.2"))
    
    # File upload settings
    MAX_FILE_SIZE_MB = int(os.getenv("MAX_FILE_SIZE_MB", "10"))
    ALLOWED_FILE_EXTENSIONS = os.getenv("ALLOWED_FILE_EXTENSIONS", "csv,xlsx").split(",")
    UPLOAD_FOLDER = os.getenv("UPLOAD_FOLDER", "data/uploads")
    
    # UI settings
    ITEMS_PER_PAGE = int(os.getenv("ITEMS_PER_PAGE", "50"))
    CHART_COLORS = os.getenv("CHART_COLORS", "#667eea,#764ba2,#f093fb,#f5576c,#4facfe").split(",")
    
    # Security settings
    SECRET_KEY = os.getenv("SECRET_KEY", "your-secret-key-change-this")
    SESSION_TIMEOUT = int(os.getenv("SESSION_TIMEOUT", "3600"))  # 1 hour
    
    # Logging settings
    LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO")
    LOG_FILE = os.getenv("LOG_FILE", "logs/finance_agent.log")
    
    # Feature flags
    ENABLE_LANGGRAPH = os.getenv("ENABLE_LANGGRAPH", "false").lower() == "true"
    ENABLE_WEB_INTERFACE = os.getenv("ENABLE_WEB_INTERFACE", "true").lower() == "true"
    ENABLE_NOTIFICATIONS = os.getenv("ENABLE_NOTIFICATIONS", "false").lower() == "true"

class CategoryConfig:
    """Category configuration for transaction analysis"""
    
    CATEGORIES = {
        'Food & Dining': {
            'keywords': ['restaurant', 'cafe', 'food', 'dining', 'uber eats', 'doordash'],
            'budget_percentage': 0.15,  # 15% of income
            'color': '#FF6B6B'
        },
        'Groceries': {
            'keywords': ['grocery', 'supermarket', 'whole foods', 'kroger', 'safeway'],
            'budget_percentage': 0.10,
            'color': '#4ECDC4'
        },
        'Transportation': {
            'keywords': ['uber', 'lyft', 'gas', 'fuel', 'parking', 'metro'],
            'budget_percentage': 0.08,
            'color': '#45B7D1'
        },
        'Bills & Utilities': {
            'keywords': ['electric', 'water', 'internet', 'phone', 'rent', 'mortgage'],
            'budget_percentage': 0.25,
            'color': '#96CEB4'
        },
        'Entertainment': {
            'keywords': ['netflix', 'spotify', 'movie', 'theater', 'games'],
            'budget_percentage': 0.05,
            'color': '#FFEAA7'
        },
        'Shopping': {
            'keywords': ['amazon', 'walmart', 'target', 'store', 'retail'],
            'budget_percentage': 0.10,
            'color': '#DDA0DD'
        },
        'Healthcare': {
            'keywords': ['pharmacy', 'doctor', 'hospital', 'medical', 'health'],
            'budget_percentage': 0.05,
            'color': '#98D8C8'
        }
    }

class PromptConfig:
    """Prompts for the AI agent"""
    
    SYSTEM_PROMPT = """
    You are a helpful personal finance assistant. You analyze financial transactions 
    and provide practical, actionable advice. Always be:
    - Clear and concise
    - Specific with dollar amounts
    - Positive and encouraging
    - Focused on actionable steps
    """
    
    ANALYSIS_PROMPT = """
    Analyze the following financial data and provide insights:
    
    {financial_data}
    
    Focus on:
    1. Spending patterns and trends
    2. Potential areas for improvement
    3. Positive financial behaviors
    4. Specific recommendations with dollar amounts
    """
    
    BUDGET_PROMPT = """
    Based on this spending analysis, provide 3-5 specific budget recommendations:
    
    {spending_analysis}
    
    Include:
    - Specific dollar amounts to save
    - Which categories to focus on
    - Practical tips for reducing expenses
    - Timeline for achieving goals
    """
    
    ANOMALY_PROMPT = """
    Review these potentially unusual transactions:
    
    {anomalies}
    
    For each, determine if it's:
    - Legitimate but unusual
    - Potentially fraudulent
    - Worth investigating further
    
    Provide clear explanations and recommended actions.
    """

class AlertConfig:
    """Configuration for spending alerts and notifications"""
    
    SPENDING_THRESHOLDS = {
        'Food & Dining': 500,      # Alert if monthly spending > $500
        'Shopping': 800,           # Alert if monthly spending > $800
        'Transportation': 300,     # Alert if monthly spending > $300
        'Entertainment': 200,      # Alert if monthly spending > $200
        'Single Transaction': 1000  # Alert for any single transaction > $1000
    }
    
    ANOMALY_ALERT_ENABLED = True
    BUDGET_ALERT_ENABLED = True
    WEEKLY_SUMMARY_ENABLED = False

class DatabaseConfig:
    """Database-specific configuration"""
    
    # Backup settings
    AUTO_BACKUP = True
    BACKUP_FREQUENCY_DAYS = 7
    MAX_BACKUPS = 5
    BACKUP_FOLDER = "data/backups"
    
    # Performance settings
    CONNECTION_TIMEOUT = 30
    MAX_CONNECTIONS = 10
    
    # Data retention
    TRANSACTION_RETENTION_MONTHS = 24  # Keep 2 years of data
    INSIGHTS_RETENTION_MONTHS = 12     # Keep 1 year of insights

class ReportConfig:
    """Configuration for financial reports"""
    
    DEFAULT_REPORT_PERIOD = "monthly"
    INCLUDE_CHARTS = True
    CHART_HEIGHT = 400
    CHART_WIDTH = 800
    
    # Report sections to include
    SECTIONS = {
        'spending_summary': True,
        'category_breakdown': True,
        'trend_analysis': True,
        'anomaly_report': True,
        'budget_recommendations': True,
        'savings_analysis': True
    }
    
    # Export formats
    SUPPORTED_FORMATS = ['pdf', 'html', 'json', 'csv']
    DEFAULT_FORMAT = 'html'

def get_category_color(category_name: str) -> str:
    """Get color for a specific category"""
    return CategoryConfig.CATEGORIES.get(category_name, {}).get('color', '#CCCCCC')

def get_category_budget_percentage(category_name: str) -> float:
    """Get recommended budget percentage for a category"""
    return CategoryConfig.CATEGORIES.get(category_name, {}).get('budget_percentage', 0.05)

def setup_logging():
    """Setup logging configuration"""
    import logging
    import os
    
    # Create logs directory if it doesn't exist
    log_dir = os.path.dirname(Config.LOG_FILE)
    if log_dir:
        os.makedirs(log_dir, exist_ok=True)
    
    # Configure logging
    logging.basicConfig(
        level=getattr(logging, Config.LOG_LEVEL.upper()),
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        handlers=[
            logging.FileHandler(Config.LOG_FILE),
            logging.StreamHandler()  # Also log to console
        ]
    )
    
    return logging.getLogger(__name__)

def validate_config():
    """Validate that all required configuration is present"""
    errors = []
    warnings = []
    
    # Check required settings
    if not Config.OPENAI_API_KEY:
        errors.append("OPENAI_API_KEY is required. Please set it in your .env file.")
    elif Config.OPENAI_API_KEY == "your-openai-api-key":
        errors.append("Please replace 'your-openai-api-key' with your actual OpenAI API key.")
    
    # Check model name
    valid_models = ['gpt-3.5-turbo', 'gpt-4', 'gpt-4-turbo-preview']
    if Config.MODEL_NAME not in valid_models:
        warnings.append(f"Model '{Config.MODEL_NAME}' may not be supported. Valid models: {valid_models}")
    
    # Check temperature range
    if not (0 <= Config.TEMPERATURE <= 1):
        warnings.append(f"Temperature {Config.TEMPERATURE} should be between 0 and 1.")
    
    # Check and create directories
    directories_to_create = [
        Config.DATABASE_PATH,
        Config.UPLOAD_FOLDER,
        Config.LOG_FILE,
        DatabaseConfig.BACKUP_FOLDER
    ]
    
    for path in directories_to_create:
        dir_path = os.path.dirname(path)
        if dir_path and not os.path.exists(dir_path):
            try:
                os.makedirs(dir_path, exist_ok=True)
            except Exception as e:
                errors.append(f"Cannot create directory {dir_path}: {e}")
    
    # Check file size limits
    if Config.MAX_FILE_SIZE_MB > 100:
        warnings.append(f"Large file size limit ({Config.MAX_FILE_SIZE_MB}MB) may cause performance issues.")
    
    # Check savings rate
    if not (0 <= Config.TARGET_SAVINGS_RATE <= 1):
        warnings.append(f"Target savings rate {Config.TARGET_SAVINGS_RATE} should be between 0 and 1 (0-100%).")
    
    return errors, warnings

def get_config_summary() -> dict:
    """Get a summary of current configuration"""
    return {
        'api_configured': bool(Config.OPENAI_API_KEY and Config.OPENAI_API_KEY != "your-openai-api-key"),
        'model': Config.MODEL_NAME,
        'database_path': Config.DATABASE_PATH,
        'upload_folder': Config.UPLOAD_FOLDER,
        'anomaly_sensitivity': Config.ANOMALY_SENSITIVITY,
        'target_savings_rate': f"{Config.TARGET_SAVINGS_RATE * 100:.0f}%",
        'features': {
            'langgraph_enabled': Config.ENABLE_LANGGRAPH,
            'web_interface_enabled': Config.ENABLE_WEB_INTERFACE,
            'notifications_enabled': Config.ENABLE_NOTIFICATIONS
        }
    }

# Initialize logging when module is imported
logger = setup_logging()

# Validate configuration on import (in development mode)
if __name__ == "__main__":
    print("🔧 Personal Finance Agent Configuration")
    print("=" * 50)
    
    # Show configuration summary
    summary = get_config_summary()
    
    print(f"API Configured: {'✓' if summary['api_configured'] else '✗'}")
    print(f"Model: {summary['model']}")
    print(f"Database: {summary['database_path']}")
    print(f"Upload Folder: {summary['upload_folder']}")
    print(f"Target Savings Rate: {summary['target_savings_rate']}")
    print(f"Anomaly Sensitivity: {Config.ANOMALY_SENSITIVITY}")
    
    print("\n🚀 Features:")
    for feature, enabled in summary['features'].items():
        status = "✓ Enabled" if enabled else "✗ Disabled"
        print(f"  {feature.replace('_', ' ').title()}: {status}")
    
    print("\n🏷️ Categories Configuration:")
    for category, config in CategoryConfig.CATEGORIES.items():
        budget_pct = config['budget_percentage'] * 100
        print(f"  {category}: {budget_pct:.0f}% budget, {len(config['keywords'])} keywords")
    
    print("\n📊 Alert Thresholds:")
    for category, threshold in AlertConfig.SPENDING_THRESHOLDS.items():
        print(f"  {category}: ${threshold}")
    
    # Validate configuration
    errors, warnings = validate_config()
    
    if errors:
        print("\n❌ Configuration Errors:")
        for error in errors:
            print(f"  - {error}")
    
    if warnings:
        print("\n⚠️ Configuration Warnings:")
        for warning in warnings:
            print(f"  - {warning}")
    
    if not errors and not warnings:
        print("\n✅ Configuration is valid!")
    elif not errors:
        print("\n✅ Configuration is valid (with warnings)")
    else:
        print("\n❌ Please fix configuration errors before running the application")
    
    print("\n" + "=" * 50)
    print("💡 To get started:")
    print("1. Set your OpenAI API key in the .env file")
    print("2. Run: python main.py")
    print("3. Or open: web_interface.html")