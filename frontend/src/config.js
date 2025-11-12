// Configuration for different environments
const config = {
  development: {
    apiBaseUrl: 'http://localhost:8000'
  },
  production: {
    apiBaseUrl: '/api'
  }
};

// Determine current environment
const environment = process.env.NODE_ENV || 'development';

// Export configuration for current environment
export default config[environment];