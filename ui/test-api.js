const axios = require('axios');

async function testAPI() {
  try {
    console.log('🧪 Testing API endpoint...');
    
    const response = await axios.get('http://localhost:3003/api/test');
    console.log('✅ Test successful:', response.data);
    
    // Test search
    const searchResponse = await axios.post('http://localhost:3003/api/search', {
      query: 'banking',
      backendMode: 'coveo',
      numberOfResults: 5
    });
    
    console.log('✅ Search successful:');
    console.log('Total results:', searchResponse.data.totalCount);
    console.log('Results returned:', searchResponse.data.results?.length || 0);
    console.log('Facets returned:', searchResponse.data.facets?.length || 0);
    
  } catch (error) {
    console.error('❌ Test failed:', error.response?.data || error.message);
  }
}

// Start server first, then test
const { spawn } = require('child_process');

console.log('🚀 Starting server...');
const server = spawn('node', ['server.js'], { stdio: 'pipe' });

server.stdout.on('data', (data) => {
  console.log(data.toString());
  if (data.toString().includes('Server running')) {
    setTimeout(testAPI, 2000);
  }
});

server.stderr.on('data', (data) => {
  console.error(data.toString());
});

// Cleanup
process.on('SIGINT', () => {
  server.kill();
  process.exit();
});