# Wikipedia Knowledge Search UI

A modern, responsive search interface for Wikipedia content powered by Coveo's enterprise search platform with AI-powered answers, passage retrieval, and multi-backend support.

## 🌟 Features

- **🔍 Advanced Search**: Full-text search across Wikipedia, Wikibooks, Wikinews, and Wikiquote
- **🤖 AI-Powered Answers**: Get comprehensive answers with proper citations using Coveo's generative AI
- **📄 Passage Retrieval**: Extract relevant passages with source attribution
- **💬 Interactive ChatBot**: Multi-turn conversations with context awareness
- **🎛️ Faceted Search**: Filter by project, document type, categories, and more
- **📱 Responsive Design**: Works seamlessly on desktop, tablet, and mobile
- **⚡ Real-time Results**: Fast, responsive search with loading states and animations
- **🔗 Source Attribution**: Direct links to original Wikipedia articles
- **🎨 Modern UI**: Clean, professional interface with smooth animations

## 🏗️ Architecture

- **Frontend**: React 18 with styled-components and Framer Motion
- **Backend**: Express.js server with Coveo API integration
- **Search Engine**: Coveo Cloud Platform
- **AI Features**: Coveo Generative AI for answers and chat
- **Deployment**: Static build with Express server

## 📋 Prerequisites

- **Node.js**: Version 16.x or higher
- **npm**: Version 8.x or higher
- **Coveo Organization**: With search API access
- **API Keys**: Coveo Search API key with appropriate permissions

## 🚀 Quick Start

### 1. Clone and Install

```bash
git clone <repository-url>
cd wikipedia-search-ui
npm run install-all
```

### 2. Environment Configuration

```bash
cp .env.example .env
# Edit .env with your actual Coveo credentials
```

### 3. Build and Start

```bash
# Build the React client
npm run build

# Start the production server
npm start
```

The application will be available at `http://localhost:3003`

## ⚙️ Configuration

### Environment Variables

Create a `.env` file in the root directory with the following variables:

#### Required Variables

| Variable | Description | Example |
|----------|-------------|---------|
| `COVEO_ORG_ID` | Your Coveo organization ID | `your_organization_id` |
| `COVEO_SEARCH_API_KEY` | API key with Search permissions | `your_search_api_key` |
| `COVEO_SEARCH_PIPELINE` | Search pipeline name | `your_search_pipeline` |
| `COVEO_SEARCH_HUB` | Search hub identifier | `your_search_hub` |
| `COVEO_ANSWER_CONFIG_ID` | Answer configuration ID | `your_answer_config_id` |

#### Optional Variables

| Variable | Default | Description |
|----------|---------|-------------|
| `COVEO_PLATFORM_URL` | `https://platform.cloud.coveo.com` | Coveo platform URL |
| `COVEO_RESULTS_PER_PAGE` | `20` | Number of results per page |
| `PORT` | `3003` | Server port |
| `NODE_ENV` | `development` | Environment mode |

#### Multi-Backend Support (Optional)

| Variable | Description |
|----------|-------------|
| `BEDROCK_AGENT_URL` | AWS Bedrock Agent endpoint URL |
| `COVEO_MCP_URL` | Coveo MCP (Model Context Protocol) endpoint URL |

### API Key Permissions

Your `COVEO_SEARCH_API_KEY` needs the following permissions:
- **Search API**: Read access to perform searches
- **Usage Analytics**: Write access for search analytics (optional)

## 📁 Project Structure

```
ui/
├── client/                     # React frontend application
│   ├── public/                # Static assets
│   │   ├── index.html             # HTML template
│   │   ├── favicon.ico            # App icon
│   │   └── manifest.json          # PWA manifest
│   ├── src/
│   │   ├── components/        # React components
│   │   │   ├── SearchHeader.js    # Search input and controls
│   │   │   ├── SearchResults.js   # Results display with AI answers
│   │   │   ├── Sidebar.js         # Faceted search filters
│   │   │   ├── ChatBot.js         # Interactive chat interface
│   │   │   └── QuickViewModal.js  # Content preview modal
│   │   ├── services/          # API service layer
│   │   │   └── api.js             # Coveo API integration
│   │   ├── App.js             # Main application component
│   │   ├── index.js           # React entry point
│   │   └── index.css          # Global styles and CSS reset
│   ├── package.json           # Client dependencies
│   └── build/                 # Production build (generated - not in git)
├── server.js                  # Express server
├── package.json               # Server dependencies
├── .env                       # Environment configuration (create from .env.example)
├── .env.example               # Environment template
└── README.md                  # This file
```

## 🛠️ Development

### Development Mode

Run both client and server in development mode with hot reloading:

```bash
npm run dev
```

This starts:
- React development server on `http://localhost:3000` (proxies API calls to port 3003)
- Express API server on `http://localhost:3003`

### Individual Commands

```bash
# Install all dependencies
npm run install-all

# Start only the server
npm run server

# Start only the client (in client/ directory)
npm run client

# Build production client
npm run build

# Start production server
npm start
```

### Environment Modes

- **Development**: `NODE_ENV=development` - Enables debug logging and development features
- **Production**: `NODE_ENV=production` - Optimized for performance and security

## 🔧 API Endpoints

The Express server provides the following API endpoints:

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/api/search` | POST | Perform search with faceting |
| `/api/passages` | POST | Retrieve relevant passages |
| `/api/answer` | POST | Get AI-generated answers |
| `/api/chat` | POST | Interactive chat conversations |
| `/api/test` | GET | Test Coveo connectivity |

### API Request Examples

#### Search Request
```json
POST /api/search
{
  "query": "artificial intelligence",
  "numberOfResults": 20,
  "firstResult": 0,
  "facets": {
    "project": ["wikipedia"],
    "documenttype": ["article"]
  }
}
```

#### Answer Request
```json
POST /api/answer
{
  "query": "What is machine learning?"
}
```

#### Chat Request
```json
POST /api/chat
{
  "message": "Explain blockchain technology",
  "sessionId": "unique-session-id",
  "backendMode": "coveo"
}
```

## 🎨 Customization

### Styling Architecture

The application uses a hybrid styling approach:

#### Global Styles (`client/src/index.css`)
- **CSS Reset**: Removes browser default margins, padding, and inconsistencies
- **Typography**: Sets the primary font stack (Inter) and font smoothing
- **Background**: Defines the main gradient background
- **Scrollbars**: Custom scrollbar styling for consistent appearance
- **Animations**: Global keyframes and utility classes (fadeIn, slideIn, pulse)

#### Component Styles (styled-components)
- `client/src/App.js` - Main layout and application structure
- `client/src/components/*.js` - Component-specific styled-components
- **Benefits**: Scoped styles, dynamic styling, theme support

#### File Structure
```
Styling Layers:
index.css (Global foundation)
    ↓
App.js (Layout structure)
    ↓
Components (Specific styling)
```

### Search Configuration

Modify search behavior in `server.js`:
- Results per page
- Default facets
- Search pipeline settings
- Answer configuration

### UI Components

Customize the interface by modifying React components:
- `SearchHeader.js` - Search input and controls
- `SearchResults.js` - Results display and AI answers
- `Sidebar.js` - Faceted search filters
- `ChatBot.js` - Chat interface

## � DGit Repository Setup

### What to Commit

**✅ Include in Git:**
- All source code (`src/`, `components/`, etc.)
- Configuration files (`package.json`, `package-lock.json`)
- Environment template (`.env.example`)
- Documentation (`README.md`)
- Static assets (`public/`)

**❌ Exclude from Git (in `.gitignore`):**
- `node_modules/` - Dependencies (installed via npm)
- `client/build/` - Production build (generated during deployment)
- `.env` - Environment variables (contains sensitive data)
- Log files and temporary files

### Repository Structure
```
your-repo/
├── client/src/           ✅ Commit
├── server.js            ✅ Commit  
├── package.json         ✅ Commit
├── .env.example         ✅ Commit
├── README.md            ✅ Commit
├── .gitignore           ✅ Commit
├── node_modules/        ❌ Ignored
├── client/build/        ❌ Ignored
└── .env                 ❌ Ignored
```

## 🚀 Deployment

### Production Build

1. **Build the client**:
   ```bash
   npm run build
   ```
   This creates the `client/build/` directory with optimized production files.

2. **Set production environment**:
   ```bash
   export NODE_ENV=production
   ```

3. **Start the server**:
   ```bash
   npm start
   ```

**Important**: The `client/build/` folder is generated during deployment and should NOT be committed to git. It's included in `.gitignore`.

### Docker Deployment

Create a `Dockerfile`:

```dockerfile
FROM node:18-alpine

WORKDIR /app

# Copy package files
COPY package*.json ./
COPY client/package*.json ./client/

# Install dependencies
RUN npm run install-all

# Copy source code
COPY . .

# Build client
RUN npm run build

# Expose port
EXPOSE 3003

# Start server
CMD ["npm", "start"]
```

Build and run:
```bash
docker build -t wikipedia-search-ui .
docker run -p 3003:3003 --env-file .env wikipedia-search-ui
```

### Cloud Deployment

#### AWS/Azure/GCP
- Deploy as a containerized application
- Use environment variables for configuration
- Set up load balancing for high availability
- Configure SSL/TLS certificates

#### Heroku
```bash
heroku create your-app-name
heroku config:set COVEO_ORG_ID=your_org_id
heroku config:set COVEO_SEARCH_API_KEY=your_api_key
git push heroku main
```

## 🔍 Troubleshooting

### Common Issues

1. **"Missing required Coveo configuration" Error**
   - Ensure `.env` file exists with `COVEO_ORG_ID` and `COVEO_SEARCH_API_KEY`
   - Verify API key has correct permissions

2. **Search Results Not Loading**
   - Check API key permissions
   - Verify organization ID is correct
   - Check network connectivity to Coveo platform

3. **AI Answers Not Working**
   - Ensure `COVEO_ANSWER_CONFIG_ID` is set correctly
   - Verify your Coveo organization has Generative AI enabled

4. **Build Failures**
   - Clear node_modules: `rm -rf node_modules client/node_modules`
   - Reinstall: `npm run install-all`
   - Check Node.js version compatibility

### Debug Mode

Enable debug logging by setting:
```bash
NODE_ENV=development
```

This provides detailed console output for troubleshooting.

### API Testing

Test individual API endpoints:
```bash
# Test connectivity
curl http://localhost:3003/api/test

# Test search
curl -X POST http://localhost:3003/api/search \
  -H "Content-Type: application/json" \
  -d '{"query":"test","numberOfResults":5}'
```

## 📊 Performance

### Optimization Features

- **Compression**: Gzip compression for all responses
- **Caching**: Browser caching for static assets
- **Code Splitting**: React lazy loading for components
- **Bundle Optimization**: Webpack optimization in production builds

### Performance Monitoring

Monitor key metrics:
- Search response times
- Page load times
- API error rates
- User engagement metrics

## 🔒 Security

### Security Features

- **Helmet.js**: Security headers and protection
- **CORS**: Cross-origin request handling
- **Input Validation**: Query sanitization
- **API Key Protection**: Environment variable storage

### Security Best Practices

- Never commit `.env` files to version control
- Use different API keys for different environments
- Regularly rotate API keys
- Monitor API usage for anomalies
- Implement rate limiting for production deployments

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch: `git checkout -b feature/new-feature`
3. Make your changes
4. Add tests if applicable
5. Commit your changes: `git commit -am 'Add new feature'`
6. Push to the branch: `git push origin feature/new-feature`
7. Submit a pull request

## 📄 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 🆘 Support

For support and questions:
- Check the troubleshooting section above
- Review Coveo documentation: https://docs.coveo.com/
- Create an issue in this repository
- Contact your Coveo administrator for API access issues

## 🎯 Demo Queries

Try these queries to showcase the platform's capabilities:

### AI Answer Showcase
- "What is cryptocurrency and how does it work?"
- "How do banks make money and what are their main risks?"
- "What caused the 2008 financial crisis?"

### Multi-Project Content
- "Travel banking and currency exchange"
- "Financial education and economics books"

### Rich Metadata Queries
- "Bitcoin theft and cryptocurrency security"
- "Banking regulation and Basel Accords"

## 🔄 Updates

To update the application:

1. **Pull latest changes**:
   ```bash
   git pull origin main
   ```

2. **Update dependencies**:
   ```bash
   npm run install-all
   ```

3. **Rebuild client**:
   ```bash
   npm run build
   ```

4. **Restart server**:
   ```bash
   npm start
   ```

---

**Built with ❤️ using React, Express.js, and Coveo's enterprise search platform**