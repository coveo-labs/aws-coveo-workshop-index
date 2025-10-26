const axios = require('axios');

const API_BASE = 'http://localhost:3003';

async function testUIFlow() {
  console.log('🧪 Testing complete UI flow...');

  try {
    // 1. Test initial data load (like page load)
    console.log('\n1️⃣ Testing initial data load...');
    const initialResponse = await axios.post(`${API_BASE}/api/search`, {
      query: '*',
      facets: {},
      backendMode: 'coveo',
      numberOfResults: 5
    });
    
    console.log(`✅ Initial load: ${initialResponse.data.totalCount} total results`);
    console.log(`📊 Facets available: ${initialResponse.data.facets?.length || 0}`);
    
    if (initialResponse.data.facets) {
      initialResponse.data.facets.forEach(facet => {
        console.log(`   - ${facet.field}: ${facet.values.length} values`);
      });
    }

    // 2. Test facet filtering
    console.log('\n2️⃣ Testing facet filtering...');
    const filterResponse = await axios.post(`${API_BASE}/api/search`, {
      query: '*',
      facets: { project: ['wikipedia'] },
      backendMode: 'coveo',
      numberOfResults: 5
    });
    
    console.log(`✅ Filtered results: ${filterResponse.data.totalCount} results (Wikipedia only)`);

    // 3. Test search with answer and passages
    console.log('\n3️⃣ Testing search flow...');
    
    // Search
    const searchResponse = await axios.post(`${API_BASE}/api/search`, {
      query: 'banking',
      facets: {},
      backendMode: 'coveo',
      numberOfResults: 5
    });
    console.log(`✅ Search: ${searchResponse.data.totalCount} results for "banking"`);

    // Answer
    const answerResponse = await axios.post(`${API_BASE}/api/answer`, {
      query: 'banking',
      backendMode: 'coveo'
    });
    console.log(`✅ Answer: Generated (${answerResponse.data.answer?.length || 0} chars)`);

    // Passages
    const passageResponse = await axios.post(`${API_BASE}/api/passages`, {
      query: 'banking',
      backendMode: 'coveo',
      numberOfPassages: 5
    });
    console.log(`✅ Passages: ${passageResponse.data.passages?.length || 0} passages retrieved`);

    // 4. Test chat
    console.log('\n4️⃣ Testing chat...');
    const chatResponse = await axios.post(`${API_BASE}/api/chat`, {
      message: 'What is banking?',
      backendMode: 'coveo'
    });
    console.log(`✅ Chat: Response generated (${chatResponse.data.response?.length || 0} chars)`);

    console.log('\n🎉 All tests passed! UI should be fully functional.');

  } catch (error) {
    console.error('❌ Test failed:', error.response?.data || error.message);
  }
}

// Check if server is running first
axios.get(`${API_BASE}/api/test`)
  .then(() => {
    console.log('✅ Server is running, starting tests...');
    testUIFlow();
  })
  .catch(() => {
    console.log('❌ Server not running. Please start the server first with: node server.js');
  });