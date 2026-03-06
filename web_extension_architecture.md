# Web Extension Architecture

## Overview
This document describes the architecture for converting the Apollo automation tool into a Chrome/Edge web extension that maintains the click and navigation flow with a full human clicking algorithm.

## Extension Structure

```mermaid
graph TD
    subgraph Extension Components
        A[Popup UI] --> B[Background Script]
        B --> C[Content Script]
        C --> D[Web Page DOM]
        B --> E[Storage API]
    end

    subgraph Core Functionality
        F[Position Learning]
        G[Human Clicking Algorithm]
        H[Visual Mouse Cursor]
        I[Automation Flow Control]
    end

    C --> F
    C --> G
    C --> H
    C --> I
```

## Component Details

### 1. Manifest File
- Defines extension metadata, permissions, and entry points
- Required permissions for activeTab, storage, and scripting

### 2. Popup UI
- Provides user interface for starting/stopping automation
- Allows users to trigger position learning
- Shows automation status and progress

### 3. Background Script
- Manages extension state and communication
- Handles message passing between popup and content script
- Stores learned positions using Chrome storage API

### 4. Content Script
- Injected into target web pages (LinkedIn Sales Navigator)
- Implements the core automation functionality
- Handles position learning and execution
- Manages visual mouse cursor

## Workflow

```mermaid
graph TD
    A[User opens extension popup] --> B[User starts position learning]
    B --> C[Extension highlights clickable elements]
    C --> D[User clicks on target elements]
    D --> E[Positions are stored in Chrome storage]
    E --> F[User starts automation]
    F --> G[Extension executes learned click sequence]
    G --> H[Human-like mouse movements and clicks]
    H --> I[Visual mouse cursor shows activity]
    I --> J[Automation continues until stopped]
```

## Key Features

1. **Position Learning Mechanism**
   - User-guided position identification
   - Storage of coordinates for repeated use
   - No image recognition required

2. **Human Clicking Algorithm**
   - Curved mouse movement paths
   - Variable timing for natural behavior
   - Jitter and micro-pauses for realism

3. **Visual Mouse Cursor**
   - SVG-based cursor visualization
   - Smooth animations following bezier curves
   - Real-time position tracking

4. **Automation Flow**
   - Sequential execution of learned positions
   - Error handling and recovery
   - Configurable delays and timing