// cube-schema/cube.js
// Cube configuration file

module.exports = {
  
  // Database connection configuration with updated env vars
  driverFactory: () => ({
    type: 'trino',
    host: process.env.CUBEJS_DB_HOST || 'trino-coordinator',
    port: parseInt(process.env.CUBEJS_DB_PORT) || 8080,
    catalog: process.env.CUBEJS_DB_PRESTO_CATALOG || 'postgresql',
    schema: process.env.CUBEJS_DB_SCHEMA || 'public',
    user: process.env.CUBEJS_DB_USER || 'admin',
    password: process.env.CUBEJS_DB_PASS || 'admin'
  }),

 
  // API configuration
  http: {
    cors: {
      origin: '*'
    }
  },

  // Logging
  logger: (msg, params) => {
    console.log(`[CUBE] ${msg}`, params);
  }
};