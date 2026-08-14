import streamlit as st
import pandas as pd
import google.generativeai as genai
import json
import os
import re
from PIL import Image
from datetime import datetime

# ==========================================
# 1. PAGE CONFIGURATION & CUSTOM CSS
# ==========================================
st.set_page_config(
    page_title="NutriVision AI Dashboard",
    page_icon="🥗",
    layout="wide",
    initial_sidebar_state="expanded"
)

st.markdown("""
    <style>
    .stApp { background-color: #0E1117; color: #FAFAFA; }
    .metric-card { background-color: #1E2130; padding: 15px; border-radius: 10px; text-align: center; border: 1px solid #333;}
    .metric-label { font-size: 14px; color: #A0AEC0; }
    .metric-value { font-size: 24px; font-weight: bold; color: #48BB78; }
    </style>
""", unsafe_allow_html=True)

# ==========================================
# 2. SESSION STATE INITIALIZATION
# ==========================================
if "meal_logs" not in st.session_state:
    st.session_state.meal_logs = pd.DataFrame(columns=[
        "Timestamp", "Meal Name", "Calories (kcal)", "Protein (g)", "Carbs (g)", "Fat (g)", "Recommendation"
    ])

# ==========================================
# 3. API & GEMINI CONFIGURATION
# ==========================================
def get_api_key():
    if "GEMINI_API_KEY" in st.secrets:
        return st.secrets["GEMINI_API_KEY"]
    return os.environ.get("GEMINI_API_KEY")

api_key = get_api_key()

with st.sidebar:
    st.header("⚙️ Settings")
    if not api_key:
        api_key = st.text_input("Enter Gemini API Key:", type="password")
        if api_key:
            os.environ["GEMINI_API_KEY"] = api_key
            st.success("API Key saved for this session!")
    else:
        st.success("✅ API Key configured securely.")
    
    st.divider()
    st.markdown("### 🧬 NutriVision Engine")
    st.markdown("Powered by **Gemini 1.5 Multimodal**")

if not api_key:
    st.warning("⚠️ Please provide a Gemini API Key in the sidebar to activate the AI engine.")
    st.stop()

genai.configure(api_key=api_key)
# Using gemini-1.5-flash as it is fast and supports multimodal inputs efficiently
model = genai.GenerativeModel('gemini-3.5-flash') 

# ==========================================
# 4. CORE AI LOGIC (PROMPT ENGINEERING)
# ==========================================
SYSTEM_INSTRUCTION = """
You are NutriVision, an elite AI clinical nutritionist and diet analyst.
Analyze the provided input (an image of a meal or an audio transcript/voice note of a user logging their food).

YOUR GOAL: 
1. Identify the food items.
2. Accurately estimate the nutritional breakdown (Calories, Protein, Carbs, Fat).
3. Provide a brief, actionable 1-sentence health recommendation.

OUTPUT FORMAT:
You MUST respond strictly in valid JSON format, with no markdown wrappers or extra text.
{
    "meal_name": "String describing the meal",
    "calories": Integer (estimated kcal),
    "protein_g": Integer (estimated protein in grams),
    "carbs_g": Integer (estimated carbs in grams),
    "fat_g": Integer (estimated fat in grams),
    "recommendation": "String containing a brief, actionable health tip"
}
"""

def extract_json_from_response(response_text):
    try:
        # Strip potential markdown code blocks
        clean_text = re.sub(r'```json\n|```\n|```', '', response_text).strip()
        return json.loads(clean_text)
    except Exception as e:
        st.error(f"Failed to parse AI response: {str(e)}")
        return None

def analyze_input(content, input_type="image"):
    try:
        prompt = [SYSTEM_INSTRUCTION, content]
        response = model.generate_content(prompt)
        return extract_json_from_response(response.text)
    except Exception as e:
        st.error(f"API Error: {str(e)}")
        return None

# ==========================================
# 5. UI / UX & MAIN DASHBOARD
# ==========================================
st.title("🥗 NutriVision & Fitness AI Dashboard")
st.markdown("Log meals using your camera, upload images, or use voice notes. Let AI do the tracking.")

tab_dashboard, tab_vision, tab_audio = st.tabs(["📊 Dashboard & Trends", "📸 Vision Meal Logger", "🎙️ Audio Meal Logger"])

# --- TAB 1: DASHBOARD ---
with tab_dashboard:
    st.header("📈 Daily Nutrition Overview")
    df = st.session_state.meal_logs
    
    if df.empty:
        st.info("No meals logged yet. Head over to the Vision or Audio tabs to log your first meal!")
    else:
        # KPI Metrics
        total_cals = df["Calories (kcal)"].sum()
        total_prot = df["Protein (g)"].sum()
        total_carb = df["Carbs (g)"].sum()
        total_fat = df["Fat (g)"].sum()
        
        col1, col2, col3, col4 = st.columns(4)
        col1.metric(label="🔥 Total Calories", value=f"{total_cals} kcal")
        col2.metric(label="🥩 Protein", value=f"{total_prot} g")
        col3.metric(label="🍞 Carbs", value=f"{total_carb} g")
        col4.metric(label="🥑 Fat", value=f"{total_fat} g")
        
        st.divider()
        
        # Charts and Data Editor
        col_chart, col_data = st.columns([1, 1])
        
        with col_chart:
            st.subheader("Macronutrient Distribution")
            chart_data = pd.DataFrame({
                "Macros": ["Protein", "Carbs", "Fat"],
                "Grams": [total_prot, total_carb, total_fat]
            }).set_index("Macros")
            st.bar_chart(chart_data, color="#48BB78")
            
        with col_data:
            st.subheader("📝 Meal Log Book")
            # Interactive data editor allows users to correct AI estimations
            edited_df = st.data_editor(
                df, 
                use_container_width=True, 
                num_rows="dynamic",
                hide_index=True
            )
            # Sync edits back to session state
            st.session_state.meal_logs = edited_df

# --- TAB 2: VISION LOGGER ---
with tab_vision:
    st.header("📸 Snap or Upload Your Meal")
    col_input, col_preview = st.columns(2)
    
    with col_input:
        input_method = st.radio("Choose Input Method:", ["Camera", "File Upload"], horizontal=True)
        img_file = None
        
        if input_method == "Camera":
            img_file = st.camera_input("Take a picture of your plate")
        else:
            img_file = st.file_uploader("Upload meal image", type=["jpg", "jpeg", "png"])
            
    with col_preview:
        if img_file is not None:
            image = Image.open(img_file)
            st.image(image, caption="Ready for analysis", use_container_width=True)
            
            with st.form("vision_form"):
                submit_vision = st.form_submit_button("🔍 Analyze Meal", type="primary", use_container_width=True)
                
                if submit_vision:
                    with st.spinner("NutriVision AI is analyzing your plate..."):
                        result = analyze_input(image, "image")
                        
                        if result:
                            st.toast("Meal analyzed successfully!", icon="✅")
                            new_entry = {
                                "Timestamp": datetime.now().strftime("%Y-%m-%d %H:%M"),
                                "Meal Name": result.get("meal_name", "Unknown"),
                                "Calories (kcal)": result.get("calories", 0),
                                "Protein (g)": result.get("protein_g", 0),
                                "Carbs (g)": result.get("carbs_g", 0),
                                "Fat (g)": result.get("fat_g", 0),
                                "Recommendation": result.get("recommendation", "")
                            }
                            st.session_state.meal_logs.loc[len(st.session_state.meal_logs)] = new_entry
                            st.success(f"Added **{new_entry['Meal Name']}** ({new_entry['Calories (kcal)']} kcal) to your log!")
                            
                            with st.expander("View AI Insights", expanded=True):
                                st.write(f"💡 **AI Recommendation:** {new_entry['Recommendation']}")

# --- TAB 3: AUDIO LOGGER ---
with tab_audio:
    st.header("🎙️ Voice Record Your Meal")
    st.markdown("Tell me what you ate. Example: *'I just had two scrambled eggs with a slice of whole wheat toast and half an avocado.'*")
    
    audio_file = st.audio_input("Record your meal description")
    
    if audio_file is not None:
        with st.form("audio_form"):
            submit_audio = st.form_submit_button("🎧 Process Voice Log", type="primary")
            
            if submit_audio:
                with st.spinner("Transcribing and analyzing nutrition..."):
                    # Pass the audio file bytes directly to Gemini
                    audio_data = {
                        "mime_type": "audio/wav",
                        "data": audio_file.getvalue()
                    }
                    
                    result = analyze_input(audio_data, "audio")
                    
                    if result:
                        st.toast("Voice note analyzed successfully!", icon="✅")
                        new_entry = {
                            "Timestamp": datetime.now().strftime("%Y-%m-%d %H:%M"),
                            "Meal Name": result.get("meal_name", "Unknown"),
                            "Calories (kcal)": result.get("calories", 0),
                            "Protein (g)": result.get("protein_g", 0),
                            "Carbs (g)": result.get("carbs_g", 0),
                            "Fat (g)": result.get("fat_g", 0),
                            "Recommendation": result.get("recommendation", "")
                        }
                        st.session_state.meal_logs.loc[len(st.session_state.meal_logs)] = new_entry
                        st.success(f"Logged **{new_entry['Meal Name']}** from voice note!")
                        
                        with st.expander("View AI Insights", expanded=True):
                            st.write(f"💡 **AI Recommendation:** {new_entry['Recommendation']}")
