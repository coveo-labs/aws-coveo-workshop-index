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

async function checkFields() {
  try {
    console.log('🔍 Checking available fields...');
    
    const payload = {
      q: 'banking',
      numberOfResults: 1,
      pipeline: 'default',
      searchHub: 'default'
    };

    const response = await axios.post(API_URL, payload, { headers });
    
    if (response.data.results && response.data.results.length > 0) {
      const result = response.data.results[0];
      console.log('\n📋 Available fields in result:');
      console.log('Raw fields:', Object.keys(result.raw || {}));
      console.log('\n📊 Sample result:');
      console.log('Title:', result.title);
      console.log('Raw data keys:', Object.keys(result.raw || {}));
      
      // Check for our custom fields
      const customFields = ['project', 'documenttype', 'categories', 'has_image', 'language'];
      console.log('\n🎯 Custom fields status:');
      customFields.forEach(field => {
        const value = result.raw?.[field];
        console.log(`${field}: ${value !== undefined ? `"${value}"` : 'NOT FOUND'}`);
      });
    }
    
    console.log('\n🏷️ Facets returned:');
    if (response.data.facets) {
      response.data.facets.forEach(facet => {
        console.log(`- ${facet.field}: ${facet.values.length} values`);
        if (facet.values.length > 0) {
          console.log(`  Sample values: ${facet.values.slice(0, 3).map(v => v.value).join(', ')}`);
        }
      });
    }
    
  } catch (error) {
    console.error('❌ Error:', error.response?.data || error.message);
  }
}

checkFields();