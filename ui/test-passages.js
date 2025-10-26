const axios = require('axios');

const API_BASE = 'http://localhost:3003';

async function testPassages() {
  console.log('🧪 Testing Passage API...');

  try {
    const response = await axios.post(`${API_BASE}/api/passages`, {
      query: 'banking',
      backendMode: 'coveo',
      numberOfPassages: 5
    });

    console.log('📥 Passage API Response:');
    console.log('- Status:', response.status);
    console.log('- Response keys:', Object.keys(response.data));
    console.log('- Full response:', JSON.stringify(response.data, null, 2));

    if (response.data.passages) {
      console.log(`📄 Found ${response.data.passages.length} passages`);
      response.data.passages.forEach((passage, index) => {
        console.log(`  ${index + 1}. ${passage.title || 'No title'}`);
        console.log(`     Content: ${(passage.content || passage.text || '').substring(0, 100)}...`);
      });
    } else {
      console.log('❌ No passages found in response');
    }

  } catch (error) {
    console.error('❌ Passage API failed:', error.response?.data || error.message);
  }
}

// Check if server is running first
axios.get(`${API_BASE}/api/test`)
  .then(() => {
    console.log('✅ Server is running, testing passages...');
    testPassages();
  })
  .catch(() => {
    console.log('❌ Server not running. Please start the server first with: node server.js');
  });