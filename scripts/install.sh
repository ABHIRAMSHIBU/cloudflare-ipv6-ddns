#!/bin/bash
# Installation script for IPv6 DDNS Bot

set -e

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Default values
INSTALL_DIR="/opt/ipv6-ddns-bot"
SERVICE_USER="ddns-bot"
CONFIG_DIR="/etc/ipv6-ddns-bot"
LOG_DIR="/var/log/ipv6-ddns-bot"

# Function to print colored output
print_status() {
    echo -e "${GREEN}[INFO]${NC} $1"
}

print_warning() {
    echo -e "${YELLOW}[WARNING]${NC} $1"
}

print_error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

# Function to check if running as root
check_root() {
    if [[ $EUID -ne 0 ]]; then
        print_error "This script must be run as root"
        exit 1
    fi
}

# Function to install Python dependencies
install_dependencies() {
    print_status "Installing Python dependencies..."
    
    # Check if Python 3 is installed
    if ! command -v python3 &> /dev/null; then
        print_error "Python 3 is required but not installed"
        exit 1
    fi
    
    # Install pip if not present
    if ! command -v pip3 &> /dev/null; then
        print_status "Installing pip3..."
        if command -v apt-get &> /dev/null; then
            apt-get update && apt-get install -y python3-pip
        elif command -v yum &> /dev/null; then
            yum install -y python3-pip
        elif command -v pacman &> /dev/null; then
            pacman -S --noconfirm python-pip
        else
            print_error "Package manager not supported. Please install pip3 manually."
            exit 1
        fi
    fi
    
    # Install Python packages
    pip3 install -r requirements.txt
}

# Function to create service user
create_user() {
    print_status "Creating service user: $SERVICE_USER"
    
    if ! id "$SERVICE_USER" &>/dev/null; then
        useradd -r -s /bin/false -d "$INSTALL_DIR" "$SERVICE_USER"
        print_status "Created user: $SERVICE_USER"
    else
        print_warning "User $SERVICE_USER already exists"
    fi
}

# Function to create directories
create_directories() {
    print_status "Creating directories..."
    
    mkdir -p "$INSTALL_DIR"
    mkdir -p "$CONFIG_DIR"
    mkdir -p "$LOG_DIR"
    
    # Copy application files
    cp -r src/ "$INSTALL_DIR/"
    cp requirements.txt "$INSTALL_DIR/"
    cp pyproject.toml "$INSTALL_DIR/"
    
    # Set permissions
    chown -R "$SERVICE_USER:$SERVICE_USER" "$INSTALL_DIR"
    chown -R "$SERVICE_USER:$SERVICE_USER" "$LOG_DIR"
    chmod 755 "$INSTALL_DIR"
    chmod 755 "$LOG_DIR"
}

# Function to create configuration file
create_config() {
    print_status "Creating configuration file..."
    
    if [[ ! -f "$CONFIG_DIR/.env" ]]; then
        cp env.example "$CONFIG_DIR/.env"
        chown "$SERVICE_USER:$SERVICE_USER" "$CONFIG_DIR/.env"
        chmod 600 "$CONFIG_DIR/.env"
        print_warning "Please edit $CONFIG_DIR/.env with your Cloudflare API credentials"
    else
        print_warning "Configuration file already exists at $CONFIG_DIR/.env"
    fi
}

# Function to create systemd service
create_systemd_service() {
    print_status "Creating systemd service..."
    
    cat > /etc/systemd/system/ipv6-ddns-bot.service << EOF
[Unit]
Description=IPv6 Dynamic DNS Bot
After=network.target
Wants=network.target

[Service]
Type=simple
User=$SERVICE_USER
Group=$SERVICE_USER
WorkingDirectory=$INSTALL_DIR
Environment=PYTHONPATH=$INSTALL_DIR
ExecStart=/usr/bin/python3 -m src.main --continuous
ExecReload=/bin/kill -HUP \$MAINPID
Restart=always
RestartSec=10
StandardOutput=journal
StandardError=journal
SyslogIdentifier=ipv6-ddns-bot

# Security settings
NoNewPrivileges=true
PrivateTmp=true
ProtectSystem=strict
ProtectHome=true
ReadWritePaths=$LOG_DIR

[Install]
WantedBy=multi-user.target
EOF

    systemctl daemon-reload
    print_status "Systemd service created"
}

# Function to create cron job
create_cron_job() {
    print_status "Creating cron job..."
    
    # Create cron script
    cat > "$INSTALL_DIR/run_cron.sh" << 'EOF'
#!/bin/bash
# Cron job script for IPv6 DDNS Bot

cd /opt/ipv6-ddns-bot
export PYTHONPATH=/opt/ipv6-ddns-bot
/usr/bin/python3 -m src.main --once >> /var/log/ipv6-ddns-bot/cron.log 2>&1
EOF

    chmod +x "$INSTALL_DIR/run_cron.sh"
    chown "$SERVICE_USER:$SERVICE_USER" "$INSTALL_DIR/run_cron.sh"
    
    # Add to crontab (every minute)
    (crontab -u "$SERVICE_USER" -l 2>/dev/null; echo "* * * * * $INSTALL_DIR/run_cron.sh") | crontab -u "$SERVICE_USER" -
    
    print_status "Cron job created (runs every minute)"
}

# Function to create user service
create_user_service() {
    print_status "Creating user systemd service..."
    
    # Create user systemd directory
    mkdir -p "/home/$SUDO_USER/.config/systemd/user"
    
    cat > "/home/$SUDO_USER/.config/systemd/user/ipv6-ddns-bot.service" << EOF
[Unit]
Description=IPv6 Dynamic DNS Bot (User Service)
After=network.target
Wants=network.target

[Service]
Type=simple
WorkingDirectory=$INSTALL_DIR
Environment=PYTHONPATH=$INSTALL_DIR
ExecStart=/usr/bin/python3 -m src.main --continuous
ExecReload=/bin/kill -HUP \$MAINPID
Restart=always
RestartSec=10
StandardOutput=journal
StandardError=journal
SyslogIdentifier=ipv6-ddns-bot-user

[Install]
WantedBy=default.target
EOF

    # Reload user systemd
    systemctl --user daemon-reload
    print_status "User systemd service created"
}

# Function to show usage instructions
show_usage() {
    print_status "Installation completed successfully!"
    echo
    echo "Next steps:"
    echo "1. Edit configuration: $CONFIG_DIR/.env"
    echo "2. Choose deployment method:"
    echo
    echo "   System Service (recommended):"
    echo "   - sudo systemctl enable ipv6-ddns-bot"
    echo "   - sudo systemctl start ipv6-ddns-bot"
    echo "   - sudo systemctl status ipv6-ddns-bot"
    echo
    echo "   Cron Job:"
    echo "   - Already configured to run every minute"
    echo "   - Check logs: tail -f /var/log/ipv6-ddns-bot/cron.log"
    echo
    echo "   User Service:"
    echo "   - systemctl --user enable ipv6-ddns-bot"
    echo "   - systemctl --user start ipv6-ddns-bot"
    echo "   - systemctl --user status ipv6-ddns-bot"
    echo
    echo "Configuration file: $CONFIG_DIR/.env"
    echo "Logs: $LOG_DIR/"
    echo "Application: $INSTALL_DIR/"
}

# Main installation function
main() {
    print_status "Starting IPv6 DDNS Bot installation..."
    
    check_root
    install_dependencies
    create_user
    create_directories
    create_config
    create_systemd_service
    create_cron_job
    create_user_service
    show_usage
}

# Run main function
main "$@"
