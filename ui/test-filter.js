const axios = require('axios');
require('dotenv').config();

const COVEO_CONFIG = {
  ORG_ID: process.env.COVEO_ORG_ID,
  SEARCH_API_KEY: process.env.COVEO_SEARCH_API_KEY,
  PLATFORM_URL: 'https://platform.cloud.coveo.com'
};

const API_URL = `${COVEO_CONFIG.PLATFORM_URL}/rest/search/v2?organizationId=${COVEO_CONFIG.ORG_ID}`;

const headers = {
  'Authorization': `Bearer ${COVEO_CONFIG.SEARCH_API_KEY}`,
  'Content-Type': 'application/json'
};

async function testFilters() {
  console.log('🧪 Testing different filter formats...');

  const testCases = [
    { name: 'No filter', filter: undefined },
    { name: 'Project equals', filter: '@project==wikipedia' },
    { name: 'Project with quotes', filter: '@project=="wikipedia"' },
    { name: 'Project parentheses', filter: '@project==(wikipedia)' },
    { name: 'Project parentheses quotes', filter: '@project==("wikipedia")' }
  ];

  for (const testCase of testCases) {
    try {
      console.log(`\n📝 Testing: ${testCase.name}`);
      
      const payload = {
        q: 'banking',
        numberOfResults: 1,
        pipeline: 'default',
        searchHub: 'default'
      };

      if (testCase.filter) {
        payload.filterField = testCase.filter;
        console.log(`   Filter: ${testCase.filter}`);
      }

      const response = await axios.post(API_URL, payload, { headers });
      console.log(`   ✅ Success: ${response.data.totalCount} results`);
      
    } catch (error) {
      console.log(`   ❌ Error: ${error.response?.data?.message || error.message}`);
    }
  }
}

testFilters();