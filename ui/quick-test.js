const axios = require('axios');

async function quickTest() {
  try {
    console.log('🧪 Testing API...');
    
    // Test the test endpoint
    const testResponse = await axios.get('http://localhost:3003/api/test');
    console.log('✅ Test endpoint:', testResponse.data);
    
    // Test search
    const searchResponse = await axios.post('http://localhost:3003/api/search', {
      query: 'banking',
      backendMode: 'coveo',
      numberOfResults: 5
    });
    
    console.log('✅ Search endpoint:');
    console.log('- Total results:', searchResponse.data.totalCount);
    console.log('- Results returned:', searchResponse.data.results?.length || 0);
    console.log('- Facets returned:', searchResponse.data.facets?.length || 0);
    
    if (searchResponse.data.facets) {
      console.log('- Facet fields:', searchResponse.data.facets.map(f => `${f.field} (${f.values.length} values)`));
    }
    
  } catch (error) {
    console.error('❌ Error:', error.response?.status, error.response?.statusText);
    console.error('❌ Details:', error.response?.data || error.message);
  }
}

quickTest();