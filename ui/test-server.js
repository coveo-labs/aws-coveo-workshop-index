const axios = require('axios');
require('dotenv').config();

const COVEO_CONFIG = {
  ORG_ID: process.env.COVEO_ORG_ID,
  SEARCH_API_KEY: process.env.COVEO_SEARCH_API_KEY,
  PLATFORM_URL: 'https://platform.cloud.coveo.com',
  SEARCH_PIPELINE: 'default',
  SEARCH_HUB: 'default'
};

const API_URL = `${COVEO_CONFIG.PLATFORM_URL}/rest/search/v2?organizationId=${COVEO_CONFIG.ORG_ID}`;

const headers = {
  'Authorization': `Bearer ${COVEO_CONFIG.SEARCH_API_KEY}`,
  'Content-Type': 'application/json'
};

async function testCoveoAPI() {
  console.log('🧪 Testing Coveo API directly...');
  console.log('ORG_ID:', COVEO_CONFIG.ORG_ID);
  console.log('API_KEY:', COVEO_CONFIG.SEARCH_API_KEY ? `${COVEO_CONFIG.SEARCH_API_KEY.substring(0, 10)}...` : 'NOT SET');
  console.log('API_URL:', API_URL);
  console.log('');

  try {
    const payload = {
      q: 'banking',
      numberOfResults: 5,
      pipeline: COVEO_CONFIG.SEARCH_PIPELINE,
      searchHub: COVEO_CONFIG.SEARCH_HUB,
      facets: [
        { field: 'project', numberOfValues: 10 },
        { field: 'documenttype', numberOfValues: 10 }
      ]
    };

    console.log('📤 Sending payload:', JSON.stringify(payload, null, 2));

    const response = await axios.post(API_URL, payload, { headers, timeout: 30000 });

    console.log('✅ Success!');
    console.log('Status:', response.status);
    console.log('Total results:', response.data.totalCount);
    console.log('Results returned:', response.data.results?.length || 0);
    console.log('Facets returned:', response.data.facets?.length || 0);
    
    if (response.data.facets) {
      console.log('Facet fields:', response.data.facets.map(f => f.field));
    }

    if (response.data.results && response.data.results.length > 0) {
      console.log('First result title:', response.data.results[0].title);
    }

  } catch (error) {
    console.error('❌ Error:', error.response?.status, error.response?.statusText);
    console.error('❌ Error data:', JSON.stringify(error.response?.data, null, 2));
    console.error('❌ Error message:', error.message);
  }
}

testCoveoAPI();