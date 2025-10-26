# 🚀 Local Deployment Guide - Wikipedia Knowledge Search UI

A step-by-step guide to deploy and run the Wikipedia Knowledge Search UI locally on your machine.

## 📋 Prerequisites

Before starting, ensure you have:
- **Node.js** (version 16.x or higher)
- **npm** (version 8.x or higher)
- **Git** (for cloning the repository)
- **Terminal/Command Prompt** access

## 🛑 Step 1: Stop Any Existing Processes

First, kill any existing Node.js processes that might be using the ports:

### Windows (PowerShell/CMD):
```cmd
# Kill processes on port 3003 (server)
netstat -ano | findstr :3003
taskkill /PID <PID_NUMBER> /F

# Kill processes on port 3000 (React dev server)
netstat -ano | findstr :3000
taskkill /PID <PID_NUMBER> /F

# Alternative: Kill all Node.js processes (use with caution)
taskkill /IM node.exe /F
```

### macOS/Linux:
```bash
# Kill processes on port 3003 (server)
lsof -ti:3003 | xargs kill -9

# Kill processes on port 3000 (React dev server)
lsof -ti:3000 | xargs kill -9

# Alternative: Kill all Node.js processes (use with caution)
pkill -f node
```

## 📁 Step 2: Clone and Navigate to Repository

```bash
# Clone the repository
git clone <your-repository-url>

# Navigate to the UI directory
cd wikipedia-search-ui/ui

# Verify you're in the correct directory
pwd
ls -la
```

## ⚙️ Step 3: Environment Configuration

```bash
# Copy the environment template
cp .env.example .env

# Edit the .env file with your actual Coveo credentials
# Use your preferred text editor (nano, vim, code, notepad, etc.)
nano .env
# OR
code .env
# OR on Windows
notepad .env
```

**Required variables to update in `.env`:**
```env
COVEO_ORG_ID=your_actual_organization_id
COVEO_SEARCH_API_KEY=your_actual_search_api_key
COVEO_SEARCH_PIPELINE=your_actual_search_pipeline
COVEO_SEARCH_HUB=your_actual_search_hub
COVEO_ANSWER_CONFIG_ID=your_actual_answer_config_id
```

## 📦 Step 4: Install Dependencies

```bash
# Install all dependencies (server + client)
npm run install-all

# Verify installations
npm list --depth=0
cd client && npm list --depth=0 && cd ..
```

## 🏗️ Step 5: Build the React Client

```bash
# Build the React application for production
npm run build

# Verify the build was created
ls -la client/build/
```

**Expected output:**
```
client/build/
├── static/
├── index.html
├── favicon.ico
├── manifest.json
└── asset-manifest.json
```

## 🚀 Step 6: Start the Production Server

```bash
# Set production environment (optional but recommended)
export NODE_ENV=production  # macOS/Linux
# OR
set NODE_ENV=production     # Windows CMD
# OR
$env:NODE_ENV="production"  # Windows PowerShell

# Start the server
npm start
```

**Expected output:**
```
🔧 Coveo Configuration:
ORG_ID: your_org_id
SEARCH_API_KEY: xx12345678...
PLATFORM_URL: https://platform.cloud.coveo.com
SEARCH_PIPELINE: your_pipeline
SEARCH_HUB: your_hub
ANSWER_CONFIG_ID: your_config_id
🚀 Server starting on port 3003...
🌐 Serving static files from: /path/to/ui/client/build
✅ Server is running on http://localhost:3003
```

## 🌐 Step 7: Access the Application

Open your web browser and navigate to:
```
http://localhost:3003
```

## 🔄 Step 8: Development Mode (Optional)

If you want to run in development mode with hot reloading:

```bash
# Stop the production server first (Ctrl+C)

# Start development mode (runs both server and client)
npm run dev
```

This will start:
- React development server on `http://localhost:3000`
- Express API server on `http://localhost:3003`
- React app will proxy API calls to the Express server

## 🛠️ Troubleshooting Commands

### Check if ports are in use:
```bash
# Windows
netstat -ano | findstr :3003
netstat -ano | findstr :3000

# macOS/Linux
lsof -i :3003
lsof -i :3000
```

### View server logs:
```bash
# If running in background, check logs
npm start > server.log 2>&1 &
tail -f server.log
```

### Test API connectivity:
```bash
# Test the API endpoint
curl http://localhost:3003/api/test

# Test search endpoint
curl -X POST http://localhost:3003/api/search \
  -H "Content-Type: application/json" \
  -d '{"query":"test","numberOfResults":5}'
```

### Clear cache and rebuild:
```bash
# Clear npm cache
npm cache clean --force

# Remove node_modules and reinstall
rm -rf node_modules client/node_modules
npm run install-all

# Rebuild client
npm run build
```

## 🔄 Complete Restart Sequence

Use this sequence when you need a complete fresh start:

```bash
# 1. Kill existing processes
pkill -f node  # macOS/Linux
# OR
taskkill /IM node.exe /F  # Windows

# 2. Navigate to project directory
cd /path/to/your/wikipedia-search-ui/ui

# 3. Clean and reinstall (if needed)
rm -rf node_modules client/node_modules client/build
npm run install-all

# 4. Verify environment configuration
cat .env  # Check your environment variables

# 5. Build and start
npm run build
npm start

# 6. Verify it's running
curl http://localhost:3003/api/test
```

## 📊 Monitoring and Logs

### View real-time logs:
```bash
# Start server with verbose logging
DEBUG=* npm start

# Or with specific debug namespace
DEBUG=express:* npm start
```

### Monitor resource usage:
```bash
# Check memory and CPU usage
top | grep node     # macOS/Linux
# OR
tasklist | findstr node.exe  # Windows
```

## 🛑 Stopping the Application

### Graceful shutdown:
```bash
# In the terminal where the server is running
Ctrl+C  # (Cmd+C on macOS)
```

### Force stop:
```bash
# Kill specific process
kill -9 <PID>  # macOS/Linux
taskkill /PID <PID> /F  # Windows

# Kill all Node processes (use with caution)
pkill -f node  # macOS/Linux
taskkill /IM node.exe /F  # Windows
```

## 🔧 Environment-Specific Commands

### Development Environment:
```bash
export NODE_ENV=development
npm run dev
```

### Production Environment:
```bash
export NODE_ENV=production
npm run build
npm start
```

### Testing Environment:
```bash
export NODE_ENV=test
npm run build
npm start
```

## 📱 Mobile Testing

To test on mobile devices on the same network:

```bash
# Find your local IP address
ipconfig  # Windows
ifconfig  # macOS/Linux

# Access from mobile device
http://YOUR_LOCAL_IP:3003
# Example: http://192.168.1.100:3003
```

## 🚨 Common Issues and Solutions

### Issue: Port already in use
```bash
# Solution: Kill the process using the port
lsof -ti:3003 | xargs kill -9  # macOS/Linux
netstat -ano | findstr :3003 && taskkill /PID <PID> /F  # Windows
```

### Issue: Build fails
```bash
# Solution: Clear cache and rebuild
npm cache clean --force
rm -rf client/node_modules client/build
cd client && npm install && npm run build && cd ..
```

### Issue: API calls failing
```bash
# Solution: Check environment variables
cat .env
# Verify all required variables are set and correct
```

### Issue: Module not found errors
```bash
# Solution: Reinstall dependencies
rm -rf node_modules client/node_modules
npm run install-all
```

## ✅ Success Checklist

After deployment, verify these items:

- [ ] Server starts without errors
- [ ] No missing environment variable warnings
- [ ] API test endpoint responds: `curl http://localhost:3003/api/test`
- [ ] Web interface loads at `http://localhost:3003`
- [ ] Search functionality works
- [ ] AI answers are generated
- [ ] Faceted filtering works
- [ ] ChatBot responds to queries

## 📞 Support

If you encounter issues:

1. **Check the logs** for error messages
2. **Verify environment variables** are correctly set
3. **Ensure all dependencies** are installed
4. **Check port availability** (3003 and 3000)
5. **Verify Coveo API credentials** and permissions
6. **Test API connectivity** with curl commands

---

**🎉 Congratulations!** Your Wikipedia Knowledge Search UI should now be running locally at `http://localhost:3003`