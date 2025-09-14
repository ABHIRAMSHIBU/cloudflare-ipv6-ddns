"""Main entry point for the IPv6 DDNS bot."""

import sys
import argparse
import logging
from .config import Config
from .ddns_bot import DDNSBot

logger = logging.getLogger(__name__)


def main():
    """Main entry point for the application."""
    parser = argparse.ArgumentParser(
        description="IPv6 Dynamic DNS bot using Cloudflare API",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Run once
  python -m src.main --once
  
  # Run continuously
  python -m src.main --continuous
  
  # Run with custom config file
  python -m src.main --config /path/to/.env --continuous
        """
    )
    
    parser.add_argument(
        "--once",
        action="store_true",
        help="Run the DDNS update once and exit"
    )
    
    parser.add_argument(
        "--continuous",
        action="store_true",
        help="Run the DDNS bot continuously (default)"
    )
    
    parser.add_argument(
        "--config",
        type=str,
        help="Path to configuration file (.env format)"
    )
    
    parser.add_argument(
        "--log-level",
        choices=["DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"],
        help="Override log level from configuration"
    )
    
    parser.add_argument(
        "--version",
        action="version",
        version="IPv6 DDNS Bot 1.0.0"
    )
    
    args = parser.parse_args()
    
    try:
        # Load configuration
        if args.config:
            import os
            os.environ["DOTENV_PATH"] = args.config
        
        config = Config.from_env()
        
        # Override log level if specified
        if args.log_level:
            config.log_level = args.log_level
        
        # Setup logging
        config.setup_logging()
        
        logger.info("Starting IPv6 DDNS Bot")
        logger.info(f"Configuration: {config}")
        
        # Create and initialize bot
        bot = DDNSBot(config)
        
        if args.once:
            # Run once mode
            logger.info("Running in single-shot mode")
            if not bot.initialize():
                logger.error("Failed to initialize bot")
                sys.exit(1)
            
            success = bot.run_once()
            if success:
                logger.info("DDNS update completed successfully")
                sys.exit(0)
            else:
                logger.error("DDNS update failed")
                sys.exit(1)
        else:
            # Continuous mode (default)
            logger.info("Running in continuous mode")
            bot.run_continuous()
            
    except KeyboardInterrupt:
        logger.info("Received interrupt signal")
        sys.exit(0)
    except Exception as e:
        logger.error(f"Fatal error: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
