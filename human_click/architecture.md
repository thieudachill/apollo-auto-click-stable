graph TD
    subgraph User Interface
        A[main function]
        B[User input for number of steps]
        C[Position learning interface]
        D[Automation control interface]
    end

    subgraph Core Logic
        E[Position learning mechanism]
        F[Multi-step position storage]
        G[Automation execution loop]
        H[Human-like clicking engine]
    end

    subgraph Human-like Behavior
        I[human_move_to with curved paths]
        J[human_click with timing variations]
        K[TDBA timing system]
        L[Position variance]
    end

    subgraph Dependencies
        M[pyautogui]
        N[time]
        O[random]
        P[math]
    end

    A --> B
    A --> C
    A --> D
    C --> E
    E --> F
    F --> G
    G --> H
    H --> I
    H --> J
    I --> K
    J --> L
    A --> M
    A --> N
    A --> O
    A --> P