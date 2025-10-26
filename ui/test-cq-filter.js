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

async function testCQFilters() {
  console.log('🧪 Testing Coveo cq (Constant Query) filters...');

  const testCases = [
    { name: 'No filter', cq: undefined },
    { name: 'Project filter', cq: '@project=="wikipedia"' },
    { name: 'Document type filter', cq: '@documenttype=="article_section"' },
    { name: 'Language filter', cq: '@language=="English"' },
    { name: 'Multiple values OR', cq: '@project=="wikipedia" OR @project=="wikidata"' },
    { name: 'Multiple fields AND', cq: '@project=="wikipedia" AND @language=="English"' }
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

      if (testCase.cq) {
        payload.cq = testCase.cq;
        console.log(`   CQ: ${testCase.cq}`);
      }

      const response = await axios.post(API_URL, payload, { headers });
      console.log(`   ✅ Success: ${response.data.totalCount} results`);
      
      if (response.data.results && response.data.results.length > 0) {
        const result = response.data.results[0];
        console.log(`   📄 Sample: ${result.title}`);
        console.log(`   🏷️ Project: ${result.raw.project}, Type: ${result.raw.documenttype}, Lang: ${result.raw.language}`);
      }
      
    } catch (error) {
      console.log(`   ❌ Error: ${error.response?.data?.message || error.message}`);
    }
  }
}

testCQFilters();