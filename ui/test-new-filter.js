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

async function testNewFilters() {
  console.log('🧪 Testing new filter formats...');

  const testCases = [
    { name: 'No filter', filter: undefined },
    { name: 'Field colon syntax', filter: 'project:"wikipedia"' },
    { name: 'Field colon no quotes', filter: 'project:wikipedia' },
    { name: 'Multiple values OR', filter: 'project:"wikipedia" OR project:"wikidata"' },
    { name: 'Simple field colon', filter: 'language:"English"' }
  ];

  for (const testCase of testCases) {
    try {
      console.log(`\n📝 Testing: ${testCase.name}`);
      
      const payload = {
        q: 'banking',
        numberOfResults: 3,
        pipeline: 'default',
        searchHub: 'default'
      };

      if (testCase.filter) {
        payload.filterField = testCase.filter;
        console.log(`   Filter: ${testCase.filter}`);
      }

      const response = await axios.post(API_URL, payload, { headers });
      console.log(`   ✅ Success: ${response.data.totalCount} results`);
      
      if (response.data.results && response.data.results.length > 0) {
        const result = response.data.results[0];
        console.log(`   📄 Sample: ${result.title}`);
        if (testCase.filter && testCase.filter.includes('project')) {
          console.log(`   🏷️ Project: ${result.raw.project}`);
        }
      }
      
    } catch (error) {
      console.log(`   ❌ Error: ${error.response?.data?.message || error.message}`);
    }
  }
}

testNewFilters();