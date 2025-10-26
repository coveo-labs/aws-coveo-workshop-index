const express = require('express');
const cors = require('cors');
const axios = require('axios');
const path = require('path');
require('dotenv').config({ path: '../.env' });
const helmet = require('helmet');
const compression = require('compression');
const { v4: uuidv4 } = require('uuid');

const app = express();
const PORT = process.env.PORT || 3003;

// Middleware
app.use(helmet({
  contentSecurityPolicy: false // Allow inline styles for development
}));
app.use(compression());
app.use(cors());
app.use(express.json());
app.use(express.static(path.join(__dirname, 'client/build')));

// Coveo Configuration - All from .env file
const COVEO_CONFIG = {
  ORG_ID: process.env.COVEO_ORG_ID,
  SEARCH_API_KEY: process.env.COVEO_SEARCH_API_KEY,
  PLATFORM_URL: process.env.COVEO_PLATFORM_URL,
  SEARCH_PIPELINE: process.env.COVEO_SEARCH_PIPELINE,
  RESULTS_PER_PAGE: parseInt(process.env.COVEO_RESULTS_PER_PAGE) || 20,
  SEARCH_HUB: process.env.COVEO_SEARCH_HUB,
  ANSWER_CONFIG_ID: process.env.COVEO_ANSWER_CONFIG_ID
};

// Debug configuration on startup
console.log('🔧 Coveo Configuration:');
console.log('ORG_ID:', COVEO_CONFIG.ORG_ID);
console.log('SEARCH_API_KEY:', COVEO_CONFIG.SEARCH_API_KEY ? `${COVEO_CONFIG.SEARCH_API_KEY.substring(0, 10)}...` : 'NOT SET');
console.log('PLATFORM_URL:', COVEO_CONFIG.PLATFORM_URL);
console.log('SEARCH_PIPELINE:', COVEO_CONFIG.SEARCH_PIPELINE);
console.log('SEARCH_HUB:', COVEO_CONFIG.SEARCH_HUB);
console.log('ANSWER_CONFIG_ID:', COVEO_CONFIG.ANSWER_CONFIG_ID);

if (!COVEO_CONFIG.ORG_ID || !COVEO_CONFIG.SEARCH_API_KEY) {
  console.error('❌ Missing required Coveo configuration!');
  console.error('Please check your .env file has COVEO_ORG_ID and COVEO_SEARCH_API_KEY');
}

// Validate required configuration
const requiredVars = ['ORG_ID', 'SEARCH_API_KEY', 'PLATFORM_URL', 'SEARCH_PIPELINE', 'SEARCH_HUB', 'ANSWER_CONFIG_ID'];
const missingVars = requiredVars.filter(key => !COVEO_CONFIG[key]);

if (missingVars.length > 0) {
  console.error('❌ Missing required environment variables:');
  missingVars.forEach(key => {
    console.error(`   - COVEO_${key}`);
  });
  console.error('Please check your .env file and ensure all required variables are set.');
}

// API URLs
const API_URLS = {
  SEARCH: `${COVEO_CONFIG.PLATFORM_URL}/rest/search/v2?organizationId=${COVEO_CONFIG.ORG_ID}`,
  SUGGEST: `${COVEO_CONFIG.PLATFORM_URL}/rest/search/v2/querySuggest?organizationId=${COVEO_CONFIG.ORG_ID}`,
  PASSAGE: `${COVEO_CONFIG.PLATFORM_URL}/rest/search/v3/passages/retrieve`,
  ANSWER: `${COVEO_CONFIG.PLATFORM_URL}/rest/organizations/${COVEO_CONFIG.ORG_ID}/answer/v1/configs/${COVEO_CONFIG.ANSWER_CONFIG_ID}/generate`,
  HTML: `${COVEO_CONFIG.PLATFORM_URL}/rest/search/v2/html?organizationId=${COVEO_CONFIG.ORG_ID}`,
  // Placeholder URLs for AWS services
  BEDROCK_AGENT: 'https://your-alb-url.com/bedrock-agent',
  COVEO_MCP: 'https://your-alb-url.com/coveo-mcp'
};

// Headers for Coveo API calls
const getCoveoHeaders = () => ({
  'Authorization': `Bearer ${COVEO_CONFIG.SEARCH_API_KEY}`,
  'Content-Type': 'application/json'
});

// Helper function to convert plain text to HTML with basic formatting
// Note: convertTextToHTML function removed - now using HTML API for all content

// Search endpoint
app.post('/api/search', async (req, res) => {
  try {
    const { query, facets = {}, backendMode = 'coveo', numberOfResults = 12, firstResult = 0 } = req.body;

    console.log('🔍 Search request:', { query, facets, backendMode, numberOfResults, firstResult });

    if (backendMode === 'coveo') {
      // Build filter expression for facets using Coveo cq syntax
      let constantQuery = '';
      if (Object.keys(facets).length > 0) {
        console.log('🔍 Building filters for:', facets);
        const filters = Object.entries(facets).map(([field, values]) => {
          const valueList = Array.isArray(values) ? values : [values];
          // Use Coveo cq syntax: @fieldName=="value"
          if (valueList.length === 1) {
            return `@${field}=="${valueList[0]}"`;
          } else {
            // Multiple values: @field=="value1" OR @field=="value2"
            return valueList.map(v => `@${field}=="${v}"`).join(' OR ');
          }
        });
        constantQuery = filters.join(' AND ');
        console.log('📝 Constant query (cq):', constantQuery);
      }

      const searchPayload = {
        locale: "en",
        debug: false,
        tab: "default",
        referrer: "",
        timezone: "America/Chicago",
        fieldsToInclude: [
          "author", "language", "urihash", "objecttype", "collection", "source",
          "permanentid", "date", "filetype", "parents", "ec_price", "ec_name",
          "ec_description", "ec_brand", "ec_category", "ec_item_group_id",
          "ec_shortdesc", "ec_thumbnails", "ec_images", "ec_promo_price",
          "ec_in_stock", "ec_rating", "project", "documenttype", "infobox_type",
          "categories", "data", "title", "clickableuri", "summary", "body"
        ],
        q: query,
        enableQuerySyntax: false,
        searchHub: COVEO_CONFIG.SEARCH_HUB,
        sortCriteria: "relevancy",
        queryCorrection: {
          enabled: true,
          options: {
            automaticallyCorrect: "whenNoResults"
          }
        },
        enableDidYouMean: false,
        facets: [
          {
            filterFacetCount: true,
            injectionDepth: 1000,
            numberOfValues: 8,
            sortCriteria: "automatic",
            resultsMustMatch: "atLeastOneValue",
            type: "specific",
            currentValues: facets.project ? facets.project.map(v => ({ value: v, state: "selected" })) : [],
            freezeCurrentValues: false,
            isFieldExpanded: false,
            preventAutoSelect: false,
            facetId: "project",
            field: "project",
            tabs: { included: [], excluded: [] },
            activeTab: ""
          },
          {
            filterFacetCount: true,
            injectionDepth: 1000,
            numberOfValues: 8,
            sortCriteria: "automatic",
            resultsMustMatch: "atLeastOneValue",
            type: "specific",
            currentValues: facets.documentType ? facets.documentType.map(v => ({ value: v, state: "selected" })) : [],
            freezeCurrentValues: false,
            isFieldExpanded: false,
            preventAutoSelect: false,
            facetId: "documenttype",
            field: "documenttype",
            tabs: { included: [], excluded: [] },
            activeTab: ""
          },
          {
            filterFacetCount: true,
            injectionDepth: 1000,
            numberOfValues: 8,
            sortCriteria: "automatic",
            resultsMustMatch: "atLeastOneValue",
            type: "specific",
            currentValues: facets.categories ? facets.categories.map(v => ({ value: v, state: "selected" })) : [],
            freezeCurrentValues: false,
            isFieldExpanded: false,
            preventAutoSelect: false,
            facetId: "categories",
            field: "categories",
            tabs: { included: [], excluded: [] },
            activeTab: ""
          },
          {
            filterFacetCount: true,
            injectionDepth: 1000,
            numberOfValues: 8,
            sortCriteria: "automatic",
            resultsMustMatch: "atLeastOneValue",
            type: "specific",
            currentValues: [],
            freezeCurrentValues: false,
            isFieldExpanded: false,
            preventAutoSelect: false,
            facetId: "infobox_type",
            field: "infobox_type",
            tabs: { included: [], excluded: [] },
            activeTab: ""
          },
          {
            filterFacetCount: true,
            injectionDepth: 1000,
            numberOfValues: 8,
            sortCriteria: "automatic",
            resultsMustMatch: "atLeastOneValue",
            type: "specific",
            currentValues: [],
            freezeCurrentValues: false,
            isFieldExpanded: false,
            preventAutoSelect: false,
            facetId: "author",
            field: "author",
            tabs: { included: [], excluded: [] },
            activeTab: ""
          }
        ],
        numberOfResults,
        firstResult,
        facetOptions: {
          freezeFacetOrder: false
        },
        pipelineRuleParameters: {
          mlGenerativeQuestionAnswering: {
            responseFormat: {
              contentFormat: ["text/markdown", "text/plain"]
            },
            citationsFieldToInclude: ["filetype"]
          }
        }
      };

      console.log('📤 Sending to Coveo:', JSON.stringify(searchPayload, null, 2));
      console.log('🔗 API URL:', API_URLS.SEARCH);

      const response = await axios.post(API_URLS.SEARCH, searchPayload, {
        headers: getCoveoHeaders(),
        timeout: 30000
      });

      console.log('📥 Coveo response status:', response.status);
      console.log('📊 Results count:', response.data.totalCount);
      console.log('🏷️ Facets count:', response.data.facets?.length || 0);

      res.json(response.data);
    } else if (backendMode === 'bedrockAgent') {
      // Placeholder for Bedrock Agent API call
      const response = await axios.post(API_URLS.BEDROCK_AGENT + '/search', {
        query,
        facets,
        numberOfResults,
        firstResult
      });
      res.json(response.data);
    } else if (backendMode === 'coveoMCP') {
      // Placeholder for Coveo MCP API call
      const response = await axios.post(API_URLS.COVEO_MCP + '/search', {
        query,
        facets,
        numberOfResults,
        firstResult
      });
      res.json(response.data);
    }
  } catch (error) {
    console.error('❌ Search error:', error.response?.status, error.response?.statusText);
    console.error('❌ Error details:', error.response?.data || error.message);
    console.error('❌ Request config:', error.config?.url, error.config?.method);
    res.status(500).json({
      error: 'Search failed',
      details: error.response?.data || error.message,
      status: error.response?.status
    });
  }
});

// Passage retrieval endpoint
app.post('/api/passages', async (req, res) => {
  try {
    const { query, backendMode = 'coveo', numberOfPassages = 5 } = req.body;

    if (backendMode === 'coveo') {
      const passagePayload = {
        query,
        numberOfPassages,
        organizationId: COVEO_CONFIG.ORG_ID,
        pipeline: COVEO_CONFIG.SEARCH_PIPELINE,
        searchHub: COVEO_CONFIG.SEARCH_HUB,
        localization: {
          locale: 'en-US',
          fallbackLocale: 'en'
        },
        additionalFields: [
          "title", "clickableuri", "project", "uniqueid", "summary"
        ],
        facets: [
          {
            filterFacetCount: true,
            injectionDepth: 1000,
            numberOfValues: 8,
            sortCriteria: "automatic",
            resultsMustMatch: "atLeastOneValue",
            type: "specific",
            currentValues: [],
            freezeCurrentValues: false,
            isFieldExpanded: false,
            preventAutoSelect: false,
            facetId: "project",
            field: "project",
            tabs: { included: [], excluded: [] },
            activeTab: ""
          }
        ],
        queryCorrection: {
          enabled: true,
          options: {
            automaticallyCorrect: "whenNoResults"
          }
        },
        analytics: {
          clientId: uuidv4(),
          clientTimestamp: new Date().toISOString(),
          originContext: "Passages",
          actionCause: "passageRetrieval",
          capture: false,
          source: ["WikiSearch@1.0.0"]
        }
      };

      console.log('📤 Passage API Request:');
      console.log('🔗 URL:', API_URLS.PASSAGE);
      console.log('📦 Payload:', JSON.stringify(passagePayload, null, 2));
      console.log('🔑 Headers:', JSON.stringify(getCoveoHeaders(), null, 2));

      const response = await axios.post(API_URLS.PASSAGE, passagePayload, {
        headers: getCoveoHeaders()
      });

      console.log('📥 Passage API Response:');
      console.log('📊 Status:', response.status);
      console.log('📋 Response Headers:', JSON.stringify(response.headers, null, 2));
      console.log('📄 Response Data:', JSON.stringify(response.data, null, 2));

      // Log specific passage data details and enhance the response
      // Handle both 'passages' and 'items' response formats
      const passages = response.data.passages || response.data.items || [];
      if (passages.length > 0) {
        console.log('🔍 Passages found:', passages.length);

        // Enhance passages with basic info (no HTML conversion - will use HTML API)
        const enhancedPassages = passages.map((passage, index) => {
          console.log(`📝 Passage ${index + 1}:`);
          console.log('  - Title:', passage.title);
          console.log('  - URI:', passage.uri);
          console.log('  - ClickableURI:', passage.clickableuri);
          console.log('  - ClickUri:', passage.clickUri);
          console.log('  - Content length:', passage.content?.length || 0);
          console.log('  - Text length:', passage.text?.length || 0);
          console.log('  - Document title:', passage.document?.title);
          console.log('  - Document uniqueid:', passage.document?.uniqueid);

          // Create a unique ID for HTML API calls
          // For passages, we need to construct it from available data
          const uniqueId = passage.document?.uniqueid || passage.id || `passage-${index}`;

          return {
            ...passage,
            // Ensure title is available from document.title if not present
            title: passage.title || passage.document?.title || 'Untitled',
            // Add clickable URI - construct from document title if not present
            clickUri: passage.clickUri || passage.clickableuri || passage.uri || 
                      (passage.document?.title ? `https://en.wikipedia.org/wiki/${encodeURIComponent(passage.document.title.replace(/ /g, '_'))}` : null),
            // Add uniqueId for HTML API calls
            uniqueId: uniqueId,
            // Keep document info
            document: passage.document
          };
        });

        // Update the response with enhanced passages
        if (response.data.passages) {
          response.data.passages = enhancedPassages;
        } else if (response.data.items) {
          // Convert items to passages format for consistency
          response.data.passages = enhancedPassages;
          delete response.data.items; // Remove original items array
        }
      }

      res.json(response.data);
    } else if (backendMode === 'bedrockAgent') {
      const response = await axios.post(API_URLS.BEDROCK_AGENT + '/passages', {
        query,
        numberOfPassages
      });
      res.json(response.data);
    } else if (backendMode === 'coveoMCP') {
      const response = await axios.post(API_URLS.COVEO_MCP + '/passages', {
        query,
        numberOfPassages
      });
      res.json(response.data);
    }
  } catch (error) {
    console.error('❌ Passage retrieval error:');
    console.error('📊 Status:', error.response?.status);
    console.error('📋 Response Headers:', error.response?.headers);
    console.error('📄 Error Data:', error.response?.data);
    console.error('🔍 Error Message:', error.message);
    console.error('🔗 Request URL:', error.config?.url);
    console.error('📦 Request Data:', error.config?.data);

    res.status(500).json({
      error: 'Passage retrieval failed',
      details: error.response?.data || error.message,
      status: error.response?.status
    });
  }
});

// Answer generation endpoint
app.post('/api/answer', async (req, res) => {
  try {
    const { query, backendMode = 'coveo' } = req.body;

    if (backendMode === 'coveo') {
      console.log('🤖 Generating answer using Coveo Answer API for:', query);

      // Use the actual Coveo Answer API with proper structure
      const answerPayload = {
        q: query,
        pipelineRuleParameters: {
          mlGenerativeQuestionAnswering: {
            responseFormat: {
              contentFormat: ["text/markdown", "text/plain"]
            },
            citationsFieldToInclude: ["filetype", "project", "documenttype"]
          }
        },
        searchHub: COVEO_CONFIG.SEARCH_HUB,
        facets: [
          {
            filterFacetCount: true,
            injectionDepth: 1000,
            numberOfValues: 8,
            sortCriteria: "automatic",
            resultsMustMatch: "atLeastOneValue",
            type: "specific",
            currentValues: [],
            freezeCurrentValues: false,
            isFieldExpanded: false,
            preventAutoSelect: false,
            facetId: "project",
            field: "project",
            tabs: { included: [], excluded: [] },
            activeTab: ""
          },
          {
            filterFacetCount: true,
            injectionDepth: 1000,
            numberOfValues: 8,
            sortCriteria: "automatic",
            resultsMustMatch: "atLeastOneValue",
            type: "specific",
            currentValues: [],
            freezeCurrentValues: false,
            isFieldExpanded: false,
            preventAutoSelect: false,
            facetId: "documenttype",
            field: "documenttype",
            tabs: { included: [], excluded: [] },
            activeTab: ""
          },
          {
            filterFacetCount: true,
            injectionDepth: 1000,
            numberOfValues: 8,
            sortCriteria: "automatic",
            resultsMustMatch: "atLeastOneValue",
            type: "specific",
            currentValues: [],
            freezeCurrentValues: false,
            isFieldExpanded: false,
            preventAutoSelect: false,
            facetId: "categories",
            field: "categories",
            tabs: { included: [], excluded: [] },
            activeTab: ""
          }
        ],
        fieldsToInclude: [
          "author", "language", "urihash", "objecttype", "collection", "source",
          "permanentid", "date", "filetype", "parents", "project", "documenttype",
          "infobox_type", "categories", "data", "title", "clickableuri", "summary"
        ],
        queryCorrection: {
          enabled: true,
          options: {
            automaticallyCorrect: "whenNoResults"
          }
        },
        enableDidYouMean: false,
        numberOfResults: 10,
        firstResult: 0,
        tab: "",
        analytics: {
          clientId: uuidv4(),
          clientTimestamp: new Date().toISOString(),
          documentReferrer: "",
          documentLocation: "WikiSearch",
          originContext: "Search",
          actionCause: "interfaceLoad",
          capture: false,
          source: ["WikiSearch@1.0.0"]
        }
      };

      console.log('📤 Answer API payload:', JSON.stringify(answerPayload, null, 2));
      console.log('🔗 Answer API URL:', API_URLS.ANSWER);

      const response = await axios.post(API_URLS.ANSWER, answerPayload, {
        headers: {
          ...getCoveoHeaders(),
          'Accept': 'text/event-stream'
        },
        timeout: 30000,
        responseType: 'stream'
      });

      console.log('📥 Answer API response status:', response.status);
      console.log('🔍 Answer API response headers:', response.headers);

      let fullAnswer = '';
      let citations = [];
      let answerGenerated = false;

      // Process the streaming response
      response.data.on('data', (chunk) => {
        const lines = chunk.toString().split('\n');

        for (const line of lines) {
          if (line.startsWith('data: ')) {
            try {
              const data = JSON.parse(line.substring(6));
              console.log('📦 Received data:', data);

              if (data.payloadType === 'genqa.messageType') {
                const payload = JSON.parse(data.payload);
                if (payload.textDelta) {
                  fullAnswer += payload.textDelta;
                }
              } else if (data.payloadType === 'genqa.citationsType') {
                const payload = JSON.parse(data.payload);
                if (payload.citations) {
                  citations = payload.citations.map(citation => ({
                    title: citation.title,
                    uri: citation.clickUri || citation.uri,
                    project: citation.fields?.project || 'unknown',
                    text: citation.text
                  }));
                }
              } else if (data.payloadType === 'genqa.endOfStreamType') {
                const payload = JSON.parse(data.payload);
                answerGenerated = payload.answerGenerated;
              }
            } catch (e) {
              console.log('⚠️ Failed to parse streaming data:', line);
            }
          }
        }
      });

      // Wait for the stream to complete
      await new Promise((resolve, reject) => {
        response.data.on('end', resolve);
        response.data.on('error', reject);
      });

      console.log('📝 Full answer generated:', fullAnswer);
      console.log('📚 Citations found:', citations.length);

      // Determine if we have a meaningful answer
      let finalAnswer = fullAnswer;
      if (!fullAnswer || fullAnswer.trim().length < 10) {
        if (citations.length > 0) {
          finalAnswer = `I found ${citations.length} relevant source${citations.length > 1 ? 's' : ''} about "${query}", but I cannot provide a comprehensive answer based on the available information. Please review the search results and passages below for detailed information.`;
        } else {
          finalAnswer = `I cannot provide a reliable answer about "${query}" based on the available information in our knowledge base. Please try rephrasing your question or search for more specific terms.`;
        }
      }

      res.json({
        answer: finalAnswer,
        citations: citations,
        answerGenerated: answerGenerated && fullAnswer && fullAnswer.trim().length > 10,
        totalResults: citations.length
      });

    } else if (backendMode === 'bedrockAgent') {
      const response = await axios.post(API_URLS.BEDROCK_AGENT + '/answer', {
        query
      });
      res.json(response.data);
    } else if (backendMode === 'coveoMCP') {
      const response = await axios.post(API_URLS.COVEO_MCP + '/answer', {
        query
      });
      res.json(response.data);
    }
  } catch (error) {
    console.error('❌ Answer API error:', error.response?.status, error.response?.statusText);
    console.error('❌ Error details:', error.response?.data || error.message);

    // If Answer API fails, fall back to search-based response
    console.log('⚠️ Falling back to search-based answer generation...');
    try {
      const searchPayload = {
        q: req.body.query,
        numberOfResults: 3,
        pipeline: COVEO_CONFIG.SEARCH_PIPELINE,
        searchHub: COVEO_CONFIG.SEARCH_HUB,
        fieldsToInclude: ['title', 'summary', 'clickableuri', 'project', 'data']
      };

      const searchResponse = await axios.post(API_URLS.SEARCH, searchPayload, {
        headers: getCoveoHeaders()
      });

      let answer = '';
      const citations = [];

      if (searchResponse.data.results && searchResponse.data.results.length > 0) {
        const topResults = searchResponse.data.results.slice(0, 2);
        let hasUsefulContent = false;

        topResults.forEach((result) => {
          // Use data field first, then fallback to summary or excerpt
          const content = result.raw.data || result.raw.summary || result.excerpt || '';
          if (content && content.trim().length > 50) {
            hasUsefulContent = true;
          }
          citations.push({
            title: result.title,
            uri: result.clickUri,
            project: result.raw.project
          });
        });

        if (hasUsefulContent) {
          answer = `I found ${topResults.length} relevant source${topResults.length > 1 ? 's' : ''} about "${req.body.query}", but I cannot generate a comprehensive answer from the available content. Please review the search results below for detailed information from our knowledge base.`;
        } else {
          answer = `I found ${topResults.length} source${topResults.length > 1 ? 's' : ''} related to "${req.body.query}", but the content is not sufficient to provide a reliable answer. Please check the search results for more details.`;
        }
      } else {
        answer = `I couldn't find any relevant information about "${req.body.query}" in our knowledge base. Please try rephrasing your question or using different search terms.`;
      }

      res.json({ answer, citations });
    } catch (fallbackError) {
      console.error('❌ Fallback search also failed:', fallbackError.message);
      res.json({
        answer: `I'm unable to provide an answer about "${req.body.query}" due to a technical issue. Please try your search again or contact support if the problem persists.`,
        citations: []
      });
    }
  }
});

// Chat endpoint
app.post('/api/chat', async (req, res) => {
  try {
    const { message, sessionId, backendMode = 'coveo' } = req.body;

    if (backendMode === 'coveo') {
      console.log('💬 Chat request (Coveo mode):', message);

      // Use the Answer API for chat responses
      const answerPayload = {
        q: message,
        pipelineRuleParameters: {
          mlGenerativeQuestionAnswering: {
            responseFormat: {
              contentFormat: ["text/markdown", "text/plain"]
            },
            citationsFieldToInclude: ["filetype", "project", "documenttype"]
          }
        },
        searchHub: COVEO_CONFIG.SEARCH_HUB,
        facets: [
          {
            filterFacetCount: true,
            injectionDepth: 1000,
            numberOfValues: 8,
            sortCriteria: "automatic",
            resultsMustMatch: "atLeastOneValue",
            type: "specific",
            currentValues: [],
            freezeCurrentValues: false,
            isFieldExpanded: false,
            preventAutoSelect: false,
            facetId: "project",
            field: "project",
            tabs: { included: [], excluded: [] },
            activeTab: ""
          }
        ],
        fieldsToInclude: [
          "author", "language", "urihash", "objecttype", "collection", "source",
          "permanentid", "date", "filetype", "parents", "project", "documenttype",
          "infobox_type", "categories", "data", "title", "clickableuri", "summary"
        ],
        queryCorrection: {
          enabled: true,
          options: {
            automaticallyCorrect: "whenNoResults"
          }
        },
        enableDidYouMean: false,
        numberOfResults: 5,
        firstResult: 0,
        analytics: {
          clientId: uuidv4(),
          clientTimestamp: new Date().toISOString(),
          originContext: "Chat",
          actionCause: "chatMessage",
          capture: false,
          source: ["WikiSearch@1.0.0"]
        }
      };

      try {
        const response = await axios.post(API_URLS.ANSWER, answerPayload, {
          headers: {
            ...getCoveoHeaders(),
            'Accept': 'text/event-stream'
          },
          timeout: 30000,
          responseType: 'stream'
        });

        let fullAnswer = '';
        let citations = [];

        // Process the streaming response
        response.data.on('data', (chunk) => {
          const lines = chunk.toString().split('\n');

          for (const line of lines) {
            if (line.startsWith('data: ')) {
              try {
                const data = JSON.parse(line.substring(6));

                if (data.payloadType === 'genqa.messageType') {
                  const payload = JSON.parse(data.payload);
                  if (payload.textDelta) {
                    fullAnswer += payload.textDelta;
                  }
                } else if (data.payloadType === 'genqa.citationsType') {
                  const payload = JSON.parse(data.payload);
                  if (payload.citations) {
                    citations = payload.citations.map(citation => ({
                      title: citation.title,
                      url: citation.clickUri || citation.uri,
                      project: citation.fields?.project || 'unknown'
                    }));
                  }
                }
              } catch (e) {
                // Ignore parsing errors
              }
            }
          }
        });

        // Wait for the stream to complete
        await new Promise((resolve, reject) => {
          response.data.on('end', resolve);
          response.data.on('error', reject);
        });

        // Determine if we have a meaningful response
        let finalResponse = fullAnswer;
        if (!fullAnswer || fullAnswer.trim().length < 10) {
          if (citations.length > 0) {
            finalResponse = `I found ${citations.length} relevant source${citations.length > 1 ? 's' : ''} about "${message}", but I cannot provide a comprehensive answer. Please check the sources below for detailed information.`;
          } else {
            finalResponse = `I cannot provide a reliable answer about "${message}" based on the available information. Please try rephrasing your question or asking about a different topic.`;
          }
        }

        res.json({
          response: finalResponse,
          sessionId: null,
          totalResults: citations.length,
          sources: citations
        });

      } catch (error) {
        console.error('💬 Chat Answer API failed, falling back to search:', error.message);

        // Fallback to search if Answer API fails
        const searchPayload = {
          q: message,
          numberOfResults: 3,
          searchHub: COVEO_CONFIG.SEARCH_HUB,
          fieldsToInclude: ['title', 'summary', 'clickableuri', 'project', 'data']
        };

        const searchResponse = await axios.post(API_URLS.SEARCH, searchPayload, {
          headers: getCoveoHeaders()
        });

        let response = '';
        if (searchResponse.data.results && searchResponse.data.results.length > 0) {
          const topResult = searchResponse.data.results[0];
          const content = topResult.raw.data || topResult.raw.summary || topResult.excerpt || '';

          if (content && content.trim().length > 50) {
            response = `I found some information related to "${message}" in our knowledge base, but I cannot provide a comprehensive answer. Please check the sources below for detailed information.`;
          } else {
            response = `I found a source titled "${topResult.title}" that may be related to "${message}", but I cannot determine if it contains the specific information you're looking for. Please review the source directly.`;
          }
        } else {
          response = `I couldn't find any relevant information about "${message}" in our knowledge base. Please try rephrasing your question with different keywords or ask about a different topic.`;
        }

        res.json({
          response,
          sessionId: null,
          totalResults: searchResponse.data.totalCount || 0,
          sources: searchResponse.data.results?.slice(0, 3).map(r => ({
            title: r.title,
            url: r.clickUri,
            project: r.raw.project || 'unknown'
          })) || []
        });
      }
    } else if (backendMode === 'bedrockAgent') {
      const response = await axios.post(API_URLS.BEDROCK_AGENT + '/chat', {
        message,
        sessionId
      });
      res.json(response.data);
    } else if (backendMode === 'coveoMCP') {
      const response = await axios.post(API_URLS.COVEO_MCP + '/chat', {
        message,
        sessionId
      });
      res.json(response.data);
    }
  } catch (error) {
    console.error('❌ Chat error:', error.response?.data || error.message);
    res.json({
      response: `I apologize, but I encountered an error while processing your message: "${message}". Please try rephrasing your question.`,
      sessionId: null
    });
  }
});

// Query suggestions endpoint
app.post('/api/suggest', async (req, res) => {
  try {
    const { query, count = 5 } = req.body;

    const response = await axios.post(API_URLS.SUGGEST, {
      q: query,
      count,
      pipeline: COVEO_CONFIG.SEARCH_PIPELINE,
      searchHub: COVEO_CONFIG.SEARCH_HUB
    }, {
      headers: getCoveoHeaders()
    });

    res.json(response.data);
  } catch (error) {
    console.error('Suggestion error:', error.response?.data || error.message);
    res.status(500).json({ error: 'Suggestions failed', details: error.response?.data || error.message });
  }
});

// HTML content endpoint
app.post('/api/html', async (req, res) => {
  try {
    const { query, uniqueId, requestedOutputSize = 0 } = req.body;

    console.log('📄 HTML content request:', { query, uniqueId, requestedOutputSize });

    if (!query || !uniqueId) {
      return res.status(400).json({
        error: 'Missing required parameters',
        details: 'Both query and uniqueId are required'
      });
    }

    // Build the query parameters
    const params = new URLSearchParams({
      enableNavigation: 'false',
      q: query,
      uniqueId: uniqueId,
      requestedOutputSize: requestedOutputSize.toString()
    });

    const htmlUrl = `${API_URLS.HTML}&${params.toString()}`;
    console.log('🔗 HTML API URL:', htmlUrl);

    const response = await axios.post(htmlUrl, {}, {
      headers: getCoveoHeaders(),
      timeout: 30000
    });

    console.log('📥 HTML API response status:', response.status);
    console.log('📄 HTML content length:', response.data?.length || 0);

    res.json({
      html: response.data,
      query: query,
      uniqueId: uniqueId
    });

  } catch (error) {
    console.error('❌ HTML content error:', error.response?.status, error.response?.statusText);
    console.error('❌ Error details:', error.response?.data || error.message);
    console.error('🔗 Request URL:', error.config?.url);

    res.status(500).json({
      error: 'HTML content retrieval failed',
      details: error.response?.data || error.message,
      status: error.response?.status
    });
  }
});

// Test endpoint to verify Coveo connection
app.get('/api/test', async (req, res) => {
  try {
    console.log('🧪 Testing Coveo connection...');

    // Simple search test
    const testPayload = {
      q: 'test',
      numberOfResults: 1,
      pipeline: COVEO_CONFIG.SEARCH_PIPELINE,
      searchHub: COVEO_CONFIG.SEARCH_HUB
    };

    const response = await axios.post(API_URLS.SEARCH, testPayload, {
      headers: getCoveoHeaders(),
      timeout: 10000
    });

    res.json({
      status: 'success',
      message: 'Coveo connection working',
      totalCount: response.data.totalCount,
      hasResults: response.data.results?.length > 0,
      facetsCount: response.data.facets?.length || 0,
      config: {
        orgId: COVEO_CONFIG.ORG_ID,
        searchHub: COVEO_CONFIG.SEARCH_HUB,
        pipeline: COVEO_CONFIG.SEARCH_PIPELINE
      }
    });
  } catch (error) {
    console.error('❌ Test failed:', error.response?.data || error.message);
    res.status(500).json({
      status: 'error',
      message: 'Coveo connection failed',
      error: error.response?.data || error.message,
      config: {
        orgId: COVEO_CONFIG.ORG_ID,
        searchHub: COVEO_CONFIG.SEARCH_HUB,
        pipeline: COVEO_CONFIG.SEARCH_PIPELINE,
        apiUrl: API_URLS.SEARCH
      }
    });
  }
});

// Serve test page
app.get('/test', (req, res) => {
  res.sendFile(path.join(__dirname, 'test.html'));
});

// Serve React app
app.get('*', (req, res) => {
  const buildPath = path.join(__dirname, 'client/build', 'index.html');
  console.log('🔍 Looking for build at:', buildPath);
  console.log('🔍 Build exists:', require('fs').existsSync(buildPath));

  if (require('fs').existsSync(buildPath)) {
    console.log('✅ Serving React app');
    res.sendFile(buildPath);
  } else {
    console.log('❌ Build not found, serving fallback');
    res.send(`
      <h1>WikiSearch Server Running</h1>
      <p>React app not built yet. Use <a href="/test">Test Page</a> to test the API.</p>
      <p>To build the React app, run: <code>cd client && npm run build</code></p>
      <p>Looking for: ${buildPath}</p>
    `);
  }
});

app.listen(PORT, () => {
  console.log(`🚀 Server running on port ${PORT}`);
  console.log(`🔍 Coveo Org ID: ${COVEO_CONFIG.ORG_ID}`);
  console.log(`📊 Search Hub: ${COVEO_CONFIG.SEARCH_HUB}`);
});