const axios = require('axios');

const API_BASE = 'http://localhost:3003';

async function testPassageDebug() {
  console.log('🧪 Testing Passage API with detailed debugging...');

  try {
    console.log('📤 Making passage API request...');
    
    const response = await axios.post(`${API_BASE}/api/passages`, {
      query: 'banking',
      backendMode: 'coveo',
      numberOfPassages: 5
    });

    console.log('📥 Passage API Response:');
    console.log('- Status:', response.status);
    console.log('- Response type:', typeof response.data);
    console.log('- Response keys:', Object.keys(response.data || {}));
    console.log('- Full response structure:');
    console.log(JSON.stringify(response.data, null, 2));

    // Check different possible structures
    if (response.data.passages) {
      console.log(`\n✅ Found passages array with ${response.data.passages.length} items`);
    } else if (response.data.results) {
      console.log(`\n✅ Found results array with ${response.data.results.length} items`);
    } else if (response.data.items) {
      console.log(`\n✅ Found items array with ${response.data.items.length} items`);
    } else if (Array.isArray(response.data)) {
      console.log(`\n✅ Response is array with ${response.data.length} items`);
    } else {
      console.log('\n❌ No recognizable passage structure found');
    }

  } catch (error) {
    console.error('❌ Passage API failed:');
    console.error('- Status:', error.response?.status);
    console.error('- Error data:', JSON.stringify(error.response?.data, null, 2));
    console.error('- Error message:', error.message);
  }
}

// Check if server is running first
axios.get(`${API_BASE}/api/test`)
  .then(() => {
    console.log('✅ Server is running, testing passage API...');
    testPassageDebug();
  })
  .catch(() => {
    console.log('❌ Server not running. Please start the server first with: node server.js');
  });