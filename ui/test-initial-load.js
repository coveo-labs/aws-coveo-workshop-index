const axios = require('axios');

const API_BASE = 'http://localhost:3003';

async function testInitialLoad() {
  console.log('🧪 Testing initial data load...');

  try {
    // Test the exact same call that the UI makes on initial load
    console.log('📤 Making initial load request...');
    
    const response = await axios.post(`${API_BASE}/api/search`, {
      query: '',
      facets: {},
      backendMode: 'coveo',
      numberOfResults: 12,
      firstResult: 0
    });

    console.log('📥 Response received:');
    console.log('- Status:', response.status);
    console.log('- Total results:', response.data.totalCount);
    console.log('- Results returned:', response.data.results?.length || 0);
    console.log('- Facets returned:', response.data.facets?.length || 0);

    if (response.data.facets && response.data.facets.length > 0) {
      console.log('\n📊 Available facets:');
      response.data.facets.forEach(facet => {
        console.log(`  - ${facet.field}: ${facet.values.length} values`);
        if (facet.values.length > 0) {
          console.log(`    Sample values: ${facet.values.slice(0, 3).map(v => v.value).join(', ')}`);
        }
      });
    }

    if (response.data.results && response.data.results.length > 0) {
      console.log('\n📄 Sample results:');
      response.data.results.slice(0, 3).forEach((result, index) => {
        console.log(`  ${index + 1}. ${result.title}`);
        console.log(`     Project: ${result.raw.project}, Type: ${result.raw.documenttype}`);
      });
    }

    return response.data;

  } catch (error) {
    console.error('❌ Initial load failed:', error.response?.data || error.message);
    return null;
  }
}

// Check if server is running first
axios.get(`${API_BASE}/api/test`)
  .then(() => {
    console.log('✅ Server is running, testing initial load...');
    testInitialLoad();
  })
  .catch(() => {
    console.log('❌ Server not running. Please start the server first with: node server.js');
  });