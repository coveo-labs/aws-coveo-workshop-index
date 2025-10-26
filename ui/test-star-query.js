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

async function testStarQuery() {
  console.log('🧪 Testing different query approaches for initial load...');

  const testCases = [
    { name: 'Star query (*)', query: '*' },
    { name: 'Empty query', query: '' },
    { name: 'Space query', query: ' ' },
    { name: 'Common word', query: 'the' }
  ];

  for (const testCase of testCases) {
    try {
      console.log(`\n📝 Testing: ${testCase.name}`);
      
      const payload = {
        q: testCase.query,
        numberOfResults: 5,
        pipeline: 'default',
        searchHub: 'default',
        facets: [
          { field: 'project', numberOfValues: 10 },
          { field: 'documenttype', numberOfValues: 15 },
          { field: 'language', numberOfValues: 10 }
        ]
      };

      console.log(`   Query: "${testCase.query}"`);

      const response = await axios.post(API_URL, payload, { headers });
      console.log(`   ✅ Success: ${response.data.totalCount} results`);
      console.log(`   📊 Facets: ${response.data.facets?.length || 0}`);
      
      if (response.data.facets && response.data.facets.length > 0) {
        response.data.facets.forEach(facet => {
          console.log(`      - ${facet.field}: ${facet.values.length} values`);
        });
      }
      
    } catch (error) {
      console.log(`   ❌ Error: ${error.response?.data?.message || error.message}`);
    }
  }
}

testStarQuery();