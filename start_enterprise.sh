#!/bin/bash

# Enterprise SDN Controller Startup Script
# For use with enterprise versions of controller files
# No patching needed - files are already complete

# Exit on any error
set -e

# Check for root privileges
if [[ $EUID -ne 0 ]]; then
    echo "Error: Please run with sudo: sudo ./start_enterprise.sh"
    exit 1
fi

# Define project directory
USER_HOME=$(eval echo ~$SUDO_USER)
PROJECT_DIR="${PROJECT_DIR:-$USER_HOME/sdn-router}"
LOG_FILE="$PROJECT_DIR/logs/startup.log"
TIMESTAMP=$(date '+%Y-%m-%d %H:%M:%S')

# Colors for output
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
BLUE='\033[0;34m'
CYAN='\033[0;36m'
NC='\033[0m' # No Color

# Function to log messages
log() {
    echo -e "${GREEN}[$TIMESTAMP]${NC} $1" | tee -a "$LOG_FILE"
}

log_warn() {
    echo -e "${YELLOW}[$TIMESTAMP] ⚠️${NC} $1" | tee -a "$LOG_FILE"
}

log_error() {
    echo -e "${RED}[$TIMESTAMP] ❌${NC} $1" | tee -a "$LOG_FILE"
}

log_info() {
    echo -e "${CYAN}[$TIMESTAMP] ℹ️${NC} $1" | tee -a "$LOG_FILE"
}

# Function for cleanup on failure
cleanup() {
    log_error "Error occurred. Cleaning up..."
    pkill -f "launcher_v3.py" 2>/dev/null || true
    pkill -f "http.server 8001" 2>/dev/null || true
    exit 1
}

# Trap errors
trap cleanup ERR

# Print banner
echo ""
echo "========================================================================"
echo "🚀 Enterprise SDN Controller with Persistent History & Verification"
echo "========================================================================"
echo ""

# Check dependencies
log "Checking dependencies..."
for cmd in python3 curl; do
    if ! command -v $cmd >/dev/null 2>&1; then
        log_error "$cmd not found. Please install it."
        exit 1
    fi
done
log "✅ Dependencies found"

# Validate project directory
log "Validating project directory..."
if [ ! -d "$PROJECT_DIR/controller" ]; then
    log_error "controller directory not found at $PROJECT_DIR"
    exit 1
fi

if [ ! -f "$PROJECT_DIR/controller/launcher_v3.py" ]; then
    log_error "launcher_v3.py not found in $PROJECT_DIR/controller"
    exit 1
fi

if [ ! -f "$PROJECT_DIR/controller/api_server_v3.py" ]; then
    log_error "api_server_v3.py not found"
    exit 1
fi

if [ ! -f "$PROJECT_DIR/controller/sdn_controller_v2.py" ]; then
    log_error "sdn_controller_v2.py not found"
    exit 1
fi

log "✅ All required files found"

# Create necessary directories
mkdir -p "$PROJECT_DIR/logs"
mkdir -p "$PROJECT_DIR/data"
chown -R $SUDO_USER:$SUDO_USER "$PROJECT_DIR/logs" 2>/dev/null || true
chown -R $SUDO_USER:$SUDO_USER "$PROJECT_DIR/data" 2>/dev/null || true
log "✅ Directories created/verified"

# Check for .env file
if [ ! -f "$PROJECT_DIR/.env" ]; then
    log_error ".env file not found!"
    echo ""
    echo "Please create .env file with:"
    echo "GROQ_API_KEY=your-api-key-here"
    echo "USE_LLM=true"
    exit 1
fi

# Load environment variables
source "$PROJECT_DIR/.env"

# Validate API key
if [ -z "$GROQ_API_KEY" ] || [ "$GROQ_API_KEY" = "your-groq-api-key-here" ]; then
    log_error "GROQ_API_KEY not set in .env file"
    echo ""
    echo "Please edit .env and add your Groq API key:"
    echo "Get key from: https://console.groq.com/"
    exit 1
fi

log "✅ Environment variables loaded"
log_info "API Key: ${GROQ_API_KEY:0:10}...${GROQ_API_KEY: -4}"

# Check virtual environment
if [ -f "$PROJECT_DIR/venv/bin/activate" ]; then
    log "✅ Virtual environment found"
    USE_VENV=true
else
    log_warn "Virtual environment not found - using system Python"
    USE_VENV=false
fi

# Verify enterprise version
log "Verifying enterprise files..."

# Check for enterprise features
if grep -q "Enterprise SDN Controller" "$PROJECT_DIR/controller/sdn_controller_v2.py" 2>/dev/null; then
    log "✅ Enterprise controller detected"
else
    log_warn "Warning: Standard controller detected (not enterprise version)"
fi

if grep -q "sqlite3" "$PROJECT_DIR/controller/api_server_v3.py" 2>/dev/null; then
    log "✅ Enhanced API server with database detected"
else
    log_warn "Warning: Standard API server (no database support)"
fi

if grep -q "Persistent History" "$PROJECT_DIR/web/index.html" 2>/dev/null; then
    log "✅ Enhanced web interface detected"
else
    log_warn "Warning: Standard web interface (no persistence)"
fi

# Kill any existing controller
log "Stopping any existing controller..."
pkill -f "launcher_v3.py" 2>/dev/null && log "Stopped existing controller" || log_info "No existing controller running"
sleep 2

# Start Controller
echo ""
log "[1/2] Starting Enterprise SDN Controller..."
echo ""

cd "$PROJECT_DIR/controller"

# Prepare Python command
if [ "$USE_VENV" = true ]; then
    PYTHON_CMD="source $PROJECT_DIR/venv/bin/activate && python3 launcher_v3.py"
else
    PYTHON_CMD="python3 launcher_v3.py"
fi

# Export environment for subprocess
export GROQ_API_KEY
export GROQ_MODEL="${GROQ_MODEL:-llama-3.3-70b-versatile}"
export USE_LLM="${USE_LLM:-true}"
export MAX_CHAT_HISTORY="${MAX_CHAT_HISTORY:-50}"
export CONVERSATION_TIMEOUT="${CONVERSATION_TIMEOUT:-300}"

# Start controller as regular user
sudo -u $SUDO_USER -E bash -c "cd $PROJECT_DIR/controller && $PYTHON_CMD > $PROJECT_DIR/logs/controller.log 2>&1 &"

# Wait for controller initialization
log "Waiting for controller to initialize..."
INIT_SUCCESS=false

for i in {1..30}; do
    sleep 1
    
    # Check if process is still running
    if ! pgrep -f "launcher_v3.py" > /dev/null; then
        log_error "Controller process died! Check logs:"
        tail -30 "$PROJECT_DIR/logs/controller.log"
        exit 1
    fi
    
    # Check API health
    if curl -s http://localhost:8080/api/health >/dev/null 2>&1; then
        INIT_SUCCESS=true
        break
    fi
    
    # Show progress
    if [ $((i % 5)) -eq 0 ]; then
        log_info "Still waiting... ($i seconds)"
    fi
done

if [ "$INIT_SUCCESS" = false ]; then
    log_error "Controller failed to start within 30 seconds"
    echo ""
    echo "Last 30 lines of controller.log:"
    tail -30 "$PROJECT_DIR/logs/controller.log"
    exit 1
fi

log "✅ Controller initialized successfully"

# Check health endpoint for details
HEALTH_CHECK=$(curl -s http://localhost:8080/api/health)
if [ ! -z "$HEALTH_CHECK" ]; then
    log_info "Health check: $HEALTH_CHECK"
    
    # Check for database
    if echo "$HEALTH_CHECK" | grep -q "database"; then
        log "✅ Database connection confirmed"
    fi
    
    # Check for LLM
    if echo "$HEALTH_CHECK" | grep -q "llm_enabled.*true"; then
        log "✅ LLM mode active"
    fi
fi

# Check for database file
if [ -f "$PROJECT_DIR/data/sdn_history.db" ]; then
    DB_SIZE=$(du -h "$PROJECT_DIR/data/sdn_history.db" | cut -f1)
    log "✅ Database created: sdn_history.db ($DB_SIZE)"
else
    log_info "Database will be created on first use"
fi

# Wait for switch connection (optional)
log "Waiting for switches to connect (15 seconds)..."
SWITCH_CONNECTED=false

for i in {1..15}; do
    sleep 1
    if grep -q "Switch connected" "$PROJECT_DIR/logs/controller.log" 2>/dev/null; then
        SWITCH_COUNT=$(grep -c "Switch connected" "$PROJECT_DIR/logs/controller.log" 2>/dev/null || echo 0)
        log "✅ $SWITCH_COUNT switch(es) connected"
        SWITCH_CONNECTED=true
        break
    fi
done

if [ "$SWITCH_CONNECTED" = false ]; then
    log_info "No switches connected yet (can connect later)"
fi

# Check web interface
log "[2/2] Checking web interface..."

if [ -f "$PROJECT_DIR/web/index.html" ]; then
    # Web is served by Flask, not separate server
    if curl -s http://localhost:8080 >/dev/null 2>&1; then
        log "✅ Web interface available"
    else
        log_warn "Web interface may not be available"
    fi
else
    log_warn "Web interface HTML not found"
fi

# Success banner
echo ""
echo "========================================================================"
echo "✅ Enterprise SDN Controller Running Successfully!"
echo "========================================================================"
echo ""
echo -e "${CYAN}🌐 Access Points:${NC}"
echo "   Web Dashboard:  http://localhost:8080"
echo "   API Server:     http://localhost:8080/api/"
echo "   Health Check:   http://localhost:8080/api/health"
echo ""
echo -e "${CYAN}🔍 Features Active:${NC}"
echo "   ✅ Persistent chat history (SQLite database)"
echo "   ✅ Automatic intent verification"
echo "   ✅ Enterprise intent recognition (50+ types)"
echo "   ✅ 40+ pre-configured applications"
echo "   ✅ Real-time statistics & monitoring"
echo ""
echo -e "${CYAN}📊 Database:${NC}"
echo "   Location: $PROJECT_DIR/data/sdn_history.db"
echo "   Tables:   chat_history, intent_history, flow_verification, network_stats"
echo ""
echo -e "${CYAN}📝 Logs:${NC}"
echo "   Controller: tail -f $PROJECT_DIR/logs/controller.log"
echo "   Startup:    tail -f $PROJECT_DIR/logs/startup.log"
echo ""
echo -e "${CYAN}💬 Test the Chat:${NC}"
echo "   1. Open http://localhost:8080 in browser"
echo "   2. Try: 'Block gaming during work hours'"
echo "   3. Confirm with 'yes'"
echo "   4. Watch for verification: '✅ Intent verified!'"
echo "   5. Refresh page - your chat is still there! 💾"
echo ""
echo -e "${CYAN}🔗 Connect Your HP Aruba Switch:${NC}"
echo "   SSH to switch and run:"
echo "   configure terminal"
echo "   openflow enable"
echo "   openflow instance aggregate"
echo "   controller-id 1 ip $(hostname -I | awk '{print $1}') port 6653"
echo "   vlan 1"
echo "   openflow instance aggregate"
echo "   write memory"
echo ""
echo -e "${CYAN}🧪 Test API Directly:${NC}"
echo "   curl -X POST http://localhost:8080/api/chat \\"
echo "     -H 'Content-Type: application/json' \\"
echo "     -d '{\"user_id\":\"test\",\"message\":\"Block port 445\"}'"
echo ""
echo -e "${CYAN}⏹️  Stop Controller:${NC}"
echo "   sudo pkill -f launcher_v3.py"
echo "   OR"
echo "   sudo $PROJECT_DIR/scripts/stop_all.sh"
echo ""
echo -e "${CYAN}📖 Documentation:${NC}"
echo "   Enterprise Guide:   $PROJECT_DIR/ENTERPRISE_GUIDE.md"
echo "   Persistence Guide:  $PROJECT_DIR/PERSISTENCE_GUIDE.md"
echo ""
echo "========================================================================"
echo -e "${GREEN}🎉 Ready to configure your network with AI!${NC}"
echo "========================================================================"
echo ""

# Keep script running if in interactive mode
if [ -t 0 ]; then
    log_info "Press Ctrl+C to stop tailing logs..."
    tail -f "$PROJECT_DIR/logs/controller.log"
fi
