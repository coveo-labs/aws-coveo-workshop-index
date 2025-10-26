const axios = require('axios');

const API_BASE = 'http://localhost:3003';

async function testAnswerAPI() {
  console.log('🧪 Testing Answer API...');

  try {
    console.log('📤 Making answer API request...');
    
    const response = await axios.post(`${API_BASE}/api/answer`, {
      query: 'What is banking?',
      backendMode: 'coveo'
    });

    console.log('📥 Answer API Response:');
    console.log('- Status:', response.status);
    console.log('- Response keys:', Object.keys(response.data));
    
    if (response.data.answer) {
      console.log('✅ Answer generated:');
      console.log('- Length:', response.data.answer.length, 'characters');
      console.log('- Preview:', response.data.answer.substring(0, 200) + '...');
    } else {
      console.log('❌ No answer in response');
    }

    if (response.data.citations && response.data.citations.length > 0) {
      console.log(`✅ Citations found: ${response.data.citations.length}`);
      response.data.citations.forEach((citation, index) => {
        console.log(`  ${index + 1}. ${citation.title}`);
        console.log(`     URI: ${citation.uri}`);
        console.log(`     Project: ${citation.project || 'N/A'}`);
      });
    } else {
      console.log('⚠️ No citations found');
    }

    if (response.data.responseId) {
      console.log('✅ Response ID:', response.data.responseId);
    }

    console.log('\n📊 Full response structure:');
    console.log(JSON.stringify(response.data, null, 2));

  } catch (error) {
    console.error('❌ Answer API failed:');
    console.error('- Status:', error.response?.status);
    console.error('- Error data:', JSON.stringify(error.response?.data, null, 2));
    console.error('- Error message:', error.message);
  }
}

// Check if server is running first
axios.get(`${API_BASE}/api/test`)
  .then(() => {
    console.log('✅ Server is running, testing Answer API...');
    testAnswerAPI();
  })
  .catch(() => {
    console.log('❌ Server not running. Please start the server first with: node server.js');
  });