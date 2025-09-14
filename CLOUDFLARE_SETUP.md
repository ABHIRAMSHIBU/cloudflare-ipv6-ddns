# Cloudflare Setup Guide

This guide will help you get your Cloudflare Zone ID and Record ID for the IPv6 DDNS Bot.

## Method 1: Automated Setup (Recommended)

Run the helper script to automatically get your Cloudflare information:

```bash
# Make sure you're in the project directory
cd /home/abhiram/projects/ddns

# Run the helper script
python scripts/get_cloudflare_info.py
```

The script will:
1. Ask for your Cloudflare API key
2. Ask for your domain (e.g., tuxforums.com)
3. Automatically find your Zone ID
4. List all AAAA records and let you choose
5. Generate a complete .env file

## Method 2: Manual Setup

### Step 1: Get Your Cloudflare API Key

1. Go to [Cloudflare Dashboard](https://dash.cloudflare.com/profile/api-tokens)
2. Click "Create Token"
3. Use "Custom token" template
4. Set permissions:
   - Zone:Edit
   - Zone:Read
5. Zone Resources: Include - Specific zone - tuxforums.com
6. Click "Continue to summary" and "Create Token"
7. Copy the token (you won't see it again!)

### Step 2: Get Your Zone ID

1. Go to your domain overview page: https://dash.cloudflare.com/
2. Click on your domain (tuxforums.com)
3. In the right sidebar, find "Zone ID"
4. Copy the Zone ID (looks like: `abc123def456ghi789`)

### Step 3: Get Your Record ID (Optional)

**Option A: Let the bot find it automatically**
- Skip this step - the bot will find the AAAA record automatically

**Option B: Get it manually**
1. Go to DNS → Records in your Cloudflare dashboard
2. Find your AAAA record for `placebo.tuxforums.com`
3. Click on the record
4. In the URL, you'll see the record ID at the end
5. Copy the Record ID

### Step 4: Create Your .env File

Create a `.env` file in the project root:

```bash
# Copy the example file
cp env.example .env

# Edit the file
nano .env
```

Fill in your values:

```env
# Cloudflare API Configuration
CLOUDFLARE_API_KEY=your_actual_api_key_here
CLOUDFLARE_ZONE_ID=your_actual_zone_id_here
CLOUDFLARE_RECORD_ID=your_actual_record_id_here

# DNS Configuration
SUBDOMAIN=placebo
DOMAIN=tuxforums.com

# Application Configuration
CHECK_INTERVAL=60
LOG_LEVEL=INFO
```

## Step 5: Test Your Configuration

```bash
# Test the configuration
python -c "from src.config import Config; print(Config.from_env())"

# Test IPv6 detection
python -c "from src.ipv6_detector import IPv6Detector; print(IPv6Detector().get_public_ipv6())"

# Test Cloudflare connection
python -c "
from src.cloudflare_client import CloudflareClient
from src.config import Config
config = Config.from_env()
client = CloudflareClient(config.cloudflare_api_key, config.cloudflare_zone_id)
print('Connection test:', client.test_connection())
"
```

## Step 6: Run the Bot

```bash
# Run once to test
python -m src.main --once --log-level DEBUG

# Run continuously
python -m src.main --continuous
```

## Troubleshooting

### "Invalid API key" Error
- Double-check your API key
- Make sure the token has Zone:Edit permissions
- Verify the token is for the correct account

### "Zone not found" Error
- Verify your Zone ID is correct
- Make sure the domain is managed by Cloudflare
- Check if the API key has access to the zone

### "Record not found" Error
- This is normal if you don't have an AAAA record yet
- The bot will create one automatically
- Or create one manually in the Cloudflare dashboard

### No IPv6 Detected
- Check if your server has IPv6 connectivity
- Test with: `ping6 2001:4860:4860::8888`
- Check firewall settings

## Example Values

For reference, here's what the values look like:

```env
# Example (replace with your actual values)
CLOUDFLARE_API_KEY=abc123def456ghi789jkl012mno345pqr678stu901vwx234yz
CLOUDFLARE_ZONE_ID=1234567890abcdef1234567890abcdef
CLOUDFLARE_RECORD_ID=9876543210fedcba9876543210fedcba
SUBDOMAIN=placebo
DOMAIN=tuxforums.com
CHECK_INTERVAL=60
LOG_LEVEL=INFO
```

## Security Notes

- Never commit your .env file to version control
- Keep your API key secure
- Use the minimum required permissions
- Regularly rotate your API keys
- Monitor API usage in Cloudflare dashboard
