# Trino Test Platform - Project Intelligence

## Critical Implementation Patterns

### Cube.js Model Structure
- **Separation of Concerns**: Keep sales and customer data in separate cubes
- **Automatic Joins**: Use Cube.js automatic join capabilities instead of explicit dimensions
- **Multi-Cube Queries**: Generate queries that reference multiple cubes for complex relationships
- **Model Structure**: 
  - Sales cubes: Focus on sales metrics (totalSales, quantity, etc.)
  - Customer cubes: Focus on customer attributes (customerName, region, etc.)
  - Comparison cubes: Combine data from multiple sources

### NL Service Query Generation
- **Multi-Cube Approach**: Generate queries that reference both sales and customer cubes
- **Proper Field References**: Use customerName from customer cube, totalSales from sales cube
- **Automatic Joins**: Let Cube.js handle the relationships based on join definitions
- **Query Format**: Use Cube.js playground-compatible query structure

### Data Federation Strategy
- **Trino as Federation Layer**: Use Trino to connect PostgreSQL and Snowflake
- **Semantic Layer**: Cube.js provides business-friendly semantic models
- **API Layer**: REST APIs for programmatic access
- **NL Interface**: AI-powered natural language query processing

## User Preferences & Workflow

### Development Approach
- **Plan Mode**: Always start with planning and documentation
- **Memory Bank**: Maintain comprehensive documentation in memory-bank/
- **Incremental Development**: Build and test features incrementally
- **Documentation First**: Update documentation before making changes

### Testing Strategy
- **End-to-End Testing**: Test complete data flow from sources to visualization
- **API Testing**: Verify all endpoints work correctly
- **NL Query Testing**: Test natural language query generation and execution
- **Multi-Cube Testing**: Verify complex queries across multiple cubes

### Problem Resolution
- **Root Cause Analysis**: Identify the underlying issue before implementing fixes
- **Incremental Fixes**: Make small, targeted changes and test immediately
- **Documentation Updates**: Update memory bank after significant changes
- **User Communication**: Explain the problem and solution clearly

## Project-Specific Patterns

### Cube.js Best Practices
- **Model Organization**: Separate cubes for different data sources and purposes
- **Join Strategy**: Use Cube.js automatic joins rather than explicit dimensions
- **Query Generation**: Generate multi-cube queries for complex relationships
- **Performance**: Leverage Cube.js query optimization capabilities

### NL Service Patterns
- **Prompt Engineering**: Craft prompts that generate proper multi-cube queries
- **Field Mapping**: Ensure correct field references across cubes
- **Error Handling**: Provide clear error messages for failed queries
- **Query Validation**: Validate generated queries before execution

### Architecture Decisions
- **Containerization**: Use Docker Compose for all services
- **API-First Design**: All data access through REST APIs
- **Semantic Layer**: Cube.js as primary semantic layer
- **Multi-Interface**: Support web UI, chat UI, and external BI tools

## Known Challenges & Solutions

### Cube.js Model Complexity
- **Challenge**: Managing relationships between sales and customer data
- **Solution**: Use multi-cube queries with automatic joins
- **Pattern**: Keep models separate and let Cube.js handle relationships

### NL Query Generation
- **Challenge**: Generating queries that reference multiple cubes correctly
- **Solution**: Craft prompts that specify cube and field references
- **Pattern**: Use customerName from customer cube, totalSales from sales cube

### Data Federation
- **Challenge**: Connecting multiple data sources seamlessly
- **Solution**: Use Trino as federation layer with Cube.js semantic layer
- **Pattern**: Trino handles data access, Cube.js handles business logic

## Evolution of Project Decisions

### Tableau Integration Strategy
- **Initial Plan**: Integrate with Tableau Public using ngrok
- **Challenge**: Tableau Public requires TCP connections, ngrok free tier doesn't support TCP
- **Decision**: Park Tableau integration until cloud deployment
- **Rationale**: TCP connections easier in cloud environment, focus on core platform first

### Data Model Strategy
- **Initial Plan**: Expand data model with 8+ tables
- **Challenge**: Complex data model not needed for core platform demonstration
- **Decision**: Keep current 2-table setup (sales, customers)
- **Rationale**: Sufficient for POC, can expand when BI tools are integrated

### Platform Focus
- **Initial Plan**: Build comprehensive POC with many features
- **Challenge**: Platform needs optimization and polish
- **Decision**: Focus on core platform optimization
- **Rationale**: Better foundation for future enhancements

### Cube.js Query Strategy
- **Initial Approach**: Add customer dimensions directly to sales cubes
- **Challenge**: Redundant data and complex model structure
- **Solution**: Use multi-cube queries with automatic joins
- **Result**: Cleaner model structure and better performance

## Tool Usage Patterns

### Development Workflow
1. **Plan Mode**: Start with planning and documentation
2. **Memory Bank Review**: Read all memory bank files
3. **Implementation**: Make targeted changes
4. **Testing**: Test changes immediately
5. **Documentation**: Update memory bank after changes

### Testing Approach
1. **API Testing**: Test endpoints directly
2. **NL Query Testing**: Test natural language processing
3. **End-to-End Testing**: Test complete data flow
4. **Multi-Cube Testing**: Test complex queries

### Problem Resolution
1. **Identify Issue**: Understand the root cause
2. **Plan Fix**: Determine the best approach
3. **Implement**: Make targeted changes
4. **Test**: Verify the fix works
5. **Document**: Update memory bank

## Critical Success Factors

### Platform Stability
- All services must be healthy and operational
- End-to-end data flow must work consistently
- Error handling must be robust
- Performance must be acceptable

### User Experience
- Multiple interface options must be available
- Natural language queries must work correctly
- Data visualization must be functional
- API access must be reliable

### Documentation Quality
- Memory bank must be comprehensive and up-to-date
- User documentation must be complete
- API documentation must be accurate
- Deployment guides must be clear

### Code Quality
- Code must be maintainable and well-structured
- Error handling must be comprehensive
- Performance must be optimized
- Security must be considered

## Future Considerations

### Scalability
- Prepare for larger datasets
- Plan for more concurrent users
- Consider performance optimization
- Plan for cloud deployment

### Security
- Implement authentication and authorization
- Secure API endpoints
- Protect sensitive data
- Add monitoring and logging

### Integration
- Plan for BI tool integration
- Consider real-time data sources
- Plan for advanced analytics
- Consider machine learning integration 