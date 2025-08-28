# Overview

FlashFetch Web is a modern, single-file web application that functions as an advanced download manager. It's designed to run directly in browsers by opening `index.html` without requiring build tools, servers, or frameworks. The application specializes in high-speed downloads using parallel segmented downloading techniques while maintaining legal compliance by requiring external services for restricted platforms like YouTube.

# User Preferences

Preferred communication style: Simple, everyday language.

# System Architecture

## Frontend Architecture
- **Single-File Design**: All HTML, CSS, and JavaScript are contained within one `index.html` file for maximum portability and zero-configuration deployment
- **Vanilla JavaScript**: No frameworks or build tools required, ensuring the app runs via `file://` protocol by double-clicking the HTML file
- **Tab-Based Navigation**: Pure CSS/JS implementation with four main sections: Home (New), Queue (Active), Library (Completed), and Settings
- **Responsive Design**: Mobile-first approach with Material Design-leaning styles featuring glassmorphism cards and smooth animations

## Download Engine Architecture
- **Segmented Parallel Downloads**: Uses HTTP Range requests to split files into configurable segments (1-8, default 4) for simultaneous downloading
- **Progressive Fallback System**: 
  1. Primary: Segmented downloads with Range requests
  2. Fallback: Single-stream downloads
  3. Last resort: Native browser downloads via hidden `<a download>` elements
- **Resume Functionality**: IndexedDB-based segment mapping to resume interrupted downloads across browser sessions
- **Memory Management**: File System Access API for direct-to-disk streaming when available, with memory-aware fallbacks

## Data Storage Solutions
- **IndexedDB**: Persistent storage for download resume data, including file IDs, received ranges, ETags, and metadata
- **In-Memory Blob Management**: Temporary storage for file chunks when File System Access API is unavailable
- **File System Access API**: Direct disk streaming for supported browsers (Chrome/Edge 86+) to minimize memory usage

## Authentication and Authorization
- **CORS-Dependent Access**: Relies on server CORS headers for cross-origin downloads and progress tracking
- **Range Request Validation**: HEAD/GET requests to probe server capabilities for Accept-Ranges support
- **External Service Integration**: POST-based authentication to external download services for restricted platforms

## External Service Integration Architecture
- **Configurable Service Endpoint**: User-configurable external download service URL in settings
- **Standard API Contract**: POST requests with `{"url": "target-url"}` expecting `{"directUrl": "download-url", "filename": "optional-name"}` responses
- **CORS Compliance**: Requires external services to support CORS for browser-based integration

## Browser Compatibility Strategy
- **Feature Detection**: Progressive enhancement based on browser capabilities
- **Graceful Degradation**: Multiple fallback layers for unsupported features
- **Universal Support**: Core functionality works across all modern browsers with enhanced features for Chromium-based browsers

## Performance Optimizations
- **Exponential Backoff**: Automatic retry logic with 3 attempts per segment
- **Live Statistics**: Real-time speed calculations, ETAs, and progress tracking
- **Memory Thresholds**: Warnings for downloads exceeding 1.5GB when using in-memory storage
- **Pause/Resume Controls**: AbortController-based task management for user control

# External Dependencies

## Browser APIs
- **File System Access API**: Direct-to-disk streaming (Chrome/Edge 86+)
- **Web Notifications API**: Download completion notifications (opt-in)
- **IndexedDB**: Persistent storage for resume functionality
- **Fetch API with Range Requests**: Core download engine
- **Clipboard API**: URL detection and paste functionality

## External Services
- **User-Configured Download Services**: External endpoints for restricted platform support (YouTube, etc.)
- **CORS-Enabled File Servers**: Target download servers must support appropriate CORS headers for progress tracking

## Browser Storage
- **IndexedDB**: Download metadata, resume data, and segment mapping
- **LocalStorage**: User preferences and settings
- **SessionStorage**: Temporary UI state and clipboard monitoring

## Network Requirements
- **HTTP Range Request Support**: Server-side Accept-Ranges header support for segmented downloads
- **CORS Headers**: Cross-origin resource sharing for progress tracking and metadata retrieval
- **Content-Length Headers**: File size detection for progress calculation