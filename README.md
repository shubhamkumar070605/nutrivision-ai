
Streamlit App Link: https://shubhamkumar070605-nutrivision-ai-app-dldbgr.streamlit.app/

#  NutriVision AI Dashboard 
![Streamlit](https://img.shields.io/badge/Streamlit-FF4B4B?style=for-the-badge&logo=Streamlit&logoColor=white)
![Gemini](https://img.shields.io/badge/Google_Gemini-8E75B2?style=for-the-badge&logo=google&logoColor=white)
![Python](https://img.shields.io/badge/Python-3776AB?style=for-the-badge&logo=python&logoColor=white)

```text
===================================================
[ SYSTEM BOOT ] Loading NutriVision Core...
[ MODULES   ] Vision, Audio, LLM Parsers Active.
[ STATUS    ] Ready to track calories via Multimodal AI.
===================================================







graph TD



    A[User Accesses Web UI] --> B{Choose Input Mode}
    
    B -->|Camera/Upload| C[st.camera_input / st.file_uploader]
    B -->|Voice Record| D[st.audio_input]
    B -->|View Stats| E[Dashboard Tab]
    
    C -->|Submit Form| F[PIL.Image Processor]
    D -->|Submit Form| G[Audio Bytes Blob]
    
    F --> H[Gemini 1.5 Multimodal API]
    G --> H
    
    H -->|System Prompt Enforcement| I[Raw AI Response]
    I -->|Regex Markdown Stripper| J[JSON Payload]
    J -->|Parse Keys: Cals/Macros| K[Pandas DataFrame]
    
    K --> L[st.session_state.meal_logs]
    
    L --> E
    E --> M[st.metric / st.bar_chart]
    E --> N[st.data_editor]
