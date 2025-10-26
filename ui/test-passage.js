const axios = require('axios');
require('dotenv').config({ path: '../.env' });

// Coveo Configuration
const COVEO_CONFIG = {
  ORG_ID: process.env.COVEO_ORG_ID,
  SEARCH_API_KEY: process.env.COVEO_SEARCH_API_KEY,
  PLATFORM_URL: process.env.COVEO_PLATFORM_URL || 'https://platform.cloud.coveo.com',
  SEARCH_PIPELINE: process.env.COVEO_SEARCH_PIPELINE,
  SEARCH_HUB: process.env.COVEO_SEARCH_HUB
};

// API URLs
const API_URLS = {
  PASSAGE: `${COVEO_CONFIG.PLATFORM_URL}/rest/search/v3/passages/retrieve`
};

// Headers for Coveo API calls
const getCoveoHeaders = () => ({
  'Authorization': `Bearer ${COVEO_CONFIG.SEARCH_API_KEY}`,
  'Content-Type': 'application/json'
});

async function testPassageRetrieval() {
  console.log('🧪 Testing Passage Retrieval API');
  console.log('================================');
  console.log('Query: "Is tap water safe in Tokyo?"');
  console.log('');

  const query = "Is tap water safe in Tokyo?";
  
  // Test with comprehensive field inclusion
  const passagePayload = {
    query,
    numberOfPassages: 3,
    organizationId: COVEO_CONFIG.ORG_ID,
    pipeline: COVEO_CONFIG.SEARCH_PIPELINE,
    searchHub: COVEO_CONFIG.SEARCH_HUB,
    localization: {
      locale: 'en-US',
      fallbackLocale: 'en'
    },
    // Use additionalFields as per Coveo Passages V3 API spec
    additionalFields: [
      "title", "clickableuri", "project", "documenttype", "summary"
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
      clientId: "test-passage-client",
      clientTimestamp: new Date().toISOString(),
      originContext: "Passages",
      actionCause: "passageRetrieval",
      capture: false,
      source: ["WikiSearch@1.0.0"]
    }
  };

  try {
    console.log('📤 Request Details:');
    console.log('🔗 URL:', API_URLS.PASSAGE);
    console.log('🔑 Headers:', JSON.stringify(getCoveoHeaders(), null, 2));
    console.log('📦 Payload:', JSON.stringify(passagePayload, null, 2));
    console.log('');

    const response = await axios.post(API_URLS.PASSAGE, passagePayload, {
      headers: getCoveoHeaders(),
      timeout: 30000
    });

    console.log('📥 Response Details:');
    console.log('📊 Status:', response.status);
    console.log('📋 Response Headers:', JSON.stringify(response.headers, null, 2));
    console.log('');

    console.log('📄 Full Response Data:');
    console.log(JSON.stringify(response.data, null, 2));
    console.log('');

    // Detailed analysis of passages
    if (response.data.passages && response.data.passages.length > 0) {
      console.log('🔍 Detailed Passage Analysis:');
      console.log('============================');
      
      response.data.passages.forEach((passage, index) => {
        console.log(`\n📝 Passage ${index + 1}:`);
        console.log('  📌 Basic Info:');
        console.log('    - Title:', passage.title || 'N/A');
        console.log('    - URI:', passage.uri || 'N/A');
        console.log('    - Click URI:', passage.clickUri || 'N/A');
        console.log('    - Score:', passage.score || 'N/A');
        
        console.log('  📄 Content Fields:');
        console.log('    - Content length:', passage.content?.length || 0);
        console.log('    - Text length:', passage.text?.length || 0);
        console.log('    - Excerpt length:', passage.excerpt?.length || 0);
        
        if (passage.content) {
          console.log('    - Content preview:', passage.content.substring(0, 200) + '...');
        }
        if (passage.text) {
          console.log('    - Text preview:', passage.text.substring(0, 200) + '...');
        }
        if (passage.excerpt) {
          console.log('    - Excerpt preview:', passage.excerpt.substring(0, 200) + '...');
        }
        
        console.log('  🏷️ Available Fields:');
        if (passage.fields) {
          const fieldKeys = Object.keys(passage.fields);
          console.log('    - Field count:', fieldKeys.length);
          console.log('    - Field names:', fieldKeys.join(', '));
          
          // Check for specific important fields
          if (passage.fields.data) {
            console.log('    - DATA FIELD FOUND! Length:', passage.fields.data.length);
            console.log('    - Data field preview:', passage.fields.data.substring(0, 300) + '...');
            console.log('    - Contains HTML:', passage.fields.data.includes('<'));
          }
          
          if (passage.fields.excerpt) {
            console.log('    - EXCERPT FIELD FOUND! Length:', passage.fields.excerpt.length);
            console.log('    - Excerpt field preview:', passage.fields.excerpt.substring(0, 200) + '...');
            console.log('    - Contains HTML:', passage.fields.excerpt.includes('<'));
          }
          
          if (passage.fields.body) {
            console.log('    - BODY FIELD FOUND! Length:', passage.fields.body.length);
            console.log('    - Body field preview:', passage.fields.body.substring(0, 200) + '...');
            console.log('    - Contains HTML:', passage.fields.body.includes('<'));
          }
          
          // Log all field values for debugging
          console.log('  📋 All Field Values:');
          Object.entries(passage.fields).forEach(([key, value]) => {
            if (typeof value === 'string') {
              const preview = value.length > 100 ? value.substring(0, 100) + '...' : value;
              console.log(`    - ${key}: "${preview}" (length: ${value.length})`);
            } else {
              console.log(`    - ${key}:`, value);
            }
          });
        } else {
          console.log('    - No fields object found');
        }
        
        console.log('  🔍 Raw Passage Object Keys:', Object.keys(passage));
      });
    } else {
      console.log('❌ No passages found in response');
    }

  } catch (error) {
    console.error('❌ Passage Retrieval Test Failed:');
    console.error('📊 Status:', error.response?.status);
    console.error('📋 Response Headers:', error.response?.headers);
    console.error('📄 Error Data:', JSON.stringify(error.response?.data, null, 2));
    console.error('🔍 Error Message:', error.message);
    console.error('🔗 Request URL:', error.config?.url);
    console.error('📦 Request Data:', error.config?.data);
  }
}

// Run the test
console.log('🚀 Starting Passage Retrieval Test...');
console.log('Configuration:');
console.log('- ORG_ID:', COVEO_CONFIG.ORG_ID);
console.log('- SEARCH_HUB:', COVEO_CONFIG.SEARCH_HUB);
console.log('- PIPELINE:', COVEO_CONFIG.SEARCH_PIPELINE);
console.log('- API_KEY:', COVEO_CONFIG.SEARCH_API_KEY ? `${COVEO_CONFIG.SEARCH_API_KEY.substring(0, 10)}...` : 'NOT SET');
console.log('');

testPassageRetrieval().then(() => {
  console.log('\n✅ Test completed');
}).catch((error) => {
  console.error('\n❌ Test failed with error:', error.message);
});