graph TD
    subgraph User Interface
        A[main function in apollo_ac.py]
    end

    subgraph Core Logic
        B[run_automation_cycle in apollo_ac.py]
        C[wait_for_image_and_handle_failure in apollo_ac.py]
        D[human_click in apollo_ac.py]
    end

    subgraph AI Integration
        E[analyze_screenshot_with_ai in apollo_ac.py]
        F[gemini_client.py]
        G[Gemini API]
    end

    subgraph Dependencies
        H[pyautogui]
        I[Pillow]
        J[python-dotenv]
    end

    A --> B
    B --> C
    C --> D
    C --> E
    E --> F
    F --> G
    B --> H
    E --> I
    A --> J