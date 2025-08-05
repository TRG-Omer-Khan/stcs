# Project Brief: Trino Test Platform

## Project Overview
A comprehensive data analytics testing and exploration platform that demonstrates modern data architecture patterns with multi-source data federation, semantic layers, and AI-powered interfaces.

## Core Goals
1. **Multi-Database Federation**: Connect and query across PostgreSQL and Snowflake using Trino
2. **Semantic Layer Implementation**: Provide business-friendly data models via Cube.js
3. **AI-Powered Analytics**: Natural language query interface using Google Gemini
4. **Modern BI Integration**: Connect to enterprise tools like Tableau Public
5. **Complete Analytics Workflow**: From raw data to insights with visualization
6. **Unified Platform**: Single Docker Compose setup with all services orchestrated

## Key Requirements
- **Containerized Architecture**: Docker-based deployment for easy setup
- **REST API Layer**: Expose data through standardized APIs
- **Multi-Frontend Support**: Web UI, chat interface, and external BI tools
- **Mock Data Environment**: Safe testing environment with realistic sample data
- **Extensible Design**: Easy to add new data sources and features
- **Service Orchestration**: Unified management of all platform services

## Success Criteria
- ✅ End-to-end data flow from multiple sources to visualization
- ✅ Natural language query processing working
- ✅ Cube.js semantic layer operational
- ✅ Unified platform with all services operational
- ✅ Comprehensive mock data model for POC demonstrations
- ✅ Service health monitoring and management

## Current Status
- **Phase 1**: ✅ Basic Trino + Cube.js + NL interface working
- **Phase 2**: ✅ Unified platform with all services operational
- **Phase 3**: 🔄 Platform optimization and documentation in progress
- **Phase 4**: 📋 Cloud deployment and BI tool integration planned

## Technical Stack
- **Data Federation**: Trino (PrestoSQL)
- **Semantic Layer**: Cube.js
- **AI Interface**: Google Gemini API
- **Backend APIs**: Flask (Python)
- **Frontend**: HTML/JS with Chart.js
- **Containerization**: Docker Compose v2
- **Databases**: PostgreSQL, Snowflake
- **Orchestration**: OpenMetadata, Airflow
- **BI Integration**: Tableau Public (planned)

## Project Scope
This is a POC/demonstration platform designed to showcase modern data analytics capabilities. All data is mock/sample data suitable for public demonstration. The platform now includes comprehensive data orchestration and metadata management capabilities. 