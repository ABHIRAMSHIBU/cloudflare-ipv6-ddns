# System Architecture Diagrams

## 1. Overall System Architecture

```mermaid
graph TB
    subgraph "IPv6 DDNS Bot System"
        A[Main Entry Point] --> B[Configuration Manager]
        A --> C[DDNS Bot Orchestrator]
        
        B --> D[Environment Variables]
        B --> E[Config Validation]
        
        C --> F[IPv6 Detector]
        C --> G[Cloudflare Client]
        
        F --> H[External Services]
        F --> I[Local Interface]
        
        G --> J[Cloudflare API]
        
        H --> K[api64.ipify.org]
        H --> L[ipv6.icanhazip.com]
        H --> M[v6.ident.me]
        H --> N[ipv6.whatismyip.akamai.com]
    end
    
    subgraph "External Systems"
        O[Cloudflare DNS]
        P[IPv6 Detection Services]
    end
    
    J --> O
    H --> P
    
    style A fill:#e1f5fe
    style C fill:#f3e5f5
    style F fill:#e8f5e8
    style G fill:#fff3e0
```

## 2. Core Algorithm Flow

```mermaid
flowchart TD
    A[Start] --> B[Load Configuration]
    B --> C[Initialize Components]
    C --> D[Test Cloudflare Connection]
    D --> E[Setup DNS Record]
    E --> F[Start Update Cycle]
    
    F --> G[Detect IPv6 Address]
    G --> H[Get Current DNS Record]
    H --> I{Addresses Match?}
    
    I -->|Yes| J[No Update Needed]
    I -->|No| K[Update DNS Record]
    
    K --> L{Update Successful?}
    L -->|Yes| M[Log Success]
    L -->|No| N[Log Error]
    
    J --> O{Continuous Mode?}
    M --> O
    N --> O
    
    O -->|Yes| P[Wait Interval]
    O -->|No| Q[Exit]
    
    P --> F
    Q --> R[End]
    
    style A fill:#e8f5e8
    style R fill:#ffebee
    style I fill:#fff3e0
    style L fill:#fff3e0
    style O fill:#f3e5f5
```

## 3. IPv6 Detection Process

```mermaid
flowchart TD
    A[Start Detection] --> B[Try External Service 1]
    B --> C{Success?}
    C -->|Yes| D[Validate IPv6]
    C -->|No| E[Try External Service 2]
    
    E --> F{Success?}
    F -->|Yes| D
    F -->|No| G[Try External Service 3]
    
    G --> H{Success?}
    H -->|Yes| D
    H -->|No| I[Try External Service 4]
    
    I --> J{Success?}
    J -->|Yes| D
    J -->|No| K[Try Local Interface]
    
    K --> L{Success?}
    L -->|Yes| D
    L -->|No| M[Return None]
    
    D --> N{Valid IPv6?}
    N -->|Yes| O[Return IPv6 Address]
    N -->|No| P[Try Next Method]
    
    P --> E
    
    style A fill:#e8f5e8
    style O fill:#c8e6c9
    style M fill:#ffcdd2
    style D fill:#fff3e0
```

## 4. Cloudflare API Interaction

```mermaid
sequenceDiagram
    participant Bot as DDNS Bot
    participant CF as Cloudflare Client
    participant API as Cloudflare API
    participant DNS as DNS Records
    
    Bot->>CF: Initialize Client
    CF->>API: Test Connection
    API-->>CF: Connection OK
    
    Bot->>CF: Get DNS Record
    CF->>API: GET /dns_records/{id}
    API-->>CF: Record Data
    CF-->>Bot: DNS Record
    
    Bot->>CF: Update Record
    CF->>API: GET /dns_records/{id} (get current)
    API-->>CF: Current Record
    CF->>API: PUT /dns_records/{id}
    Note over CF,API: Include all fields: type, name, content, ttl, proxied
    API-->>CF: Update Success
    CF-->>Bot: Update Complete
    
    Bot->>DNS: Verify Update
    DNS-->>Bot: New IPv6 Address
```

## 5. Error Handling Flow

```mermaid
flowchart TD
    A[Operation Start] --> B[Try Primary Method]
    B --> C{Success?}
    C -->|Yes| D[Return Success]
    C -->|No| E[Log Error]
    
    E --> F[Try Fallback Method]
    F --> G{Success?}
    G -->|Yes| H[Log Fallback Success]
    G -->|No| I[Log Fallback Failure]
    
    H --> J[Return Success]
    I --> K[Try Next Fallback]
    
    K --> L{More Fallbacks?}
    L -->|Yes| F
    L -->|No| M[Return Failure]
    
    D --> N[Continue Operation]
    J --> N
    M --> O[Handle Failure]
    
    style A fill:#e8f5e8
    style D fill:#c8e6c9
    style J fill:#c8e6c9
    style M fill:#ffcdd2
    style E fill:#fff3e0
    style I fill:#fff3e0
```

## 6. Deployment Architecture

```mermaid
graph TB
    subgraph "Production Environment"
        A[Systemd Service] --> B[DDNS Bot Process]
        C[Cron Job] --> D[DDNS Bot Script]
        E[User Service] --> F[DDNS Bot Process]
        
        B --> G[Configuration File]
        D --> G
        F --> G
        
        G --> H[Environment Variables]
        H --> I[API Keys]
        H --> J[DNS Settings]
        
        B --> K[Log Files]
        D --> K
        F --> K
    end
    
    subgraph "External Services"
        L[Cloudflare API]
        M[IPv6 Detection Services]
    end
    
    B --> L
    D --> L
    F --> L
    
    B --> M
    D --> M
    F --> M
    
    style A fill:#e1f5fe
    style C fill:#e8f5e8
    style E fill:#f3e5f5
    style G fill:#fff3e0
```

## 7. Configuration Flow

```mermaid
flowchart TD
    A[Application Start] --> B[Load .env File]
    B --> C[Parse Environment Variables]
    C --> D[Apply Defaults]
    D --> E[Validate Configuration]
    
    E --> F{Valid?}
    F -->|Yes| G[Setup Logging]
    F -->|No| H[Show Error Messages]
    
    G --> I[Create Config Object]
    I --> J[Ready for Use]
    
    H --> K[Exit with Error]
    
    style A fill:#e8f5e8
    style J fill:#c8e6c9
    style K fill:#ffcdd2
    style E fill:#fff3e0
```

## 8. Testing Architecture

```mermaid
graph TB
    subgraph "Test Suite"
        A[Unit Tests] --> B[IPv6 Detector Tests]
        A --> C[Cloudflare Client Tests]
        A --> D[Config Tests]
        A --> E[DDNS Bot Tests]
        
        F[Integration Tests] --> G[End-to-End Workflows]
        F --> H[API Integration]
        F --> I[Configuration Testing]
        
        J[Mock Tests] --> K[HTTP Request Mocking]
        J --> L[Cloudflare API Mocking]
        J --> M[Error Condition Mocking]
    end
    
    subgraph "Test Data"
        N[Test Fixtures]
        O[Mock Responses]
        P[Test Configurations]
    end
    
    B --> N
    C --> O
    D --> P
    E --> N
    
    G --> N
    H --> O
    I --> P
    
    K --> O
    L --> O
    M --> N
    
    style A fill:#e8f5e8
    style F fill:#e1f5fe
    style J fill:#f3e5f5
```

## 9. Security Model

```mermaid
graph TB
    subgraph "Security Layers"
        A[Input Validation] --> B[IPv6 Format Validation]
        A --> C[Configuration Validation]
        A --> D[API Response Validation]
        
        E[Credential Management] --> F[Environment Variables]
        E --> G[File Permissions]
        E --> H[No Hardcoded Secrets]
        
        I[Error Handling] --> J[No Sensitive Data in Logs]
        I --> K[Graceful Degradation]
        I --> L[Secure Error Messages]
        
        M[Network Security] --> N[HTTPS Only]
        M --> O[Request Timeouts]
        M --> P[Connection Pooling]
    end
    
    subgraph "External Security"
        Q[Cloudflare API Security]
        R[IPv6 Service Security]
    end
    
    F --> Q
    N --> Q
    N --> R
    
    style A fill:#e8f5e8
    style E fill:#fff3e0
    style I fill:#f3e5f5
    style M fill:#e1f5fe
```

## 10. Monitoring and Logging

```mermaid
flowchart TD
    A[Application Events] --> B[Logging System]
    B --> C[Log Levels]
    
    C --> D[DEBUG - Detailed Info]
    C --> E[INFO - Operations]
    C --> F[WARNING - Issues]
    C --> G[ERROR - Failures]
    C --> H[CRITICAL - Critical]
    
    I[Log Destinations] --> J[Console Output]
    I --> K[File Logs]
    I --> L[System Journal]
    
    M[Monitoring Points] --> N[IPv6 Detection]
    M --> O[API Calls]
    M --> P[DNS Updates]
    M --> Q[Error Conditions]
    
    N --> B
    O --> B
    P --> B
    Q --> B
    
    style A fill:#e8f5e8
    style B fill:#e1f5fe
    style I fill:#f3e5f5
    style M fill:#fff3e0
```
