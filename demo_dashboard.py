"""
Streamlit Demo Dashboard for JanSetu
"""

import streamlit as st
import asyncio
import json
import os
from datetime import datetime

# Set page config
st.set_page_config(
    page_title="JanSetu Demo Dashboard",
    page_icon="🇮🇳",
    layout="wide"
)

# Title
st.title("🇮🇳 JanSetu - Voice AI for Rural Government Services")
st.markdown("---")

# Sidebar
st.sidebar.title("🎛️ Control Panel")
st.sidebar.markdown("### System Status")

# Mock system status
st.sidebar.success("✅ Telegram Bot: Active")
st.sidebar.success("✅ Gemini AI: Connected")
st.sidebar.success("✅ Database: Connected")
st.sidebar.warning("⚠️ RPA Service: Mock Mode")

# Main content
col1, col2 = st.columns([2, 1])

with col1:
    st.header("📊 System Overview")
    
    # Metrics
    col_m1, col_m2, col_m3, col_m4 = st.columns(4)
    
    with col_m1:
        st.metric("Total Users", "0", "0")
    
    with col_m2:
        st.metric("Active Sessions", "0", "0")
    
    with col_m3:
        st.metric("Processed Requests", "0", "0")
    
    with col_m4:
        st.metric("Success Rate", "0%", "0%")
    
    # Recent Activity
    st.subheader("📈 Recent Activity")
    st.info("No recent activity. Start by configuring your Telegram bot token.")
    
    # Configuration
    st.subheader("⚙️ Configuration")
    
    with st.expander("🤖 Telegram Bot Configuration"):
        bot_token = st.text_input(
            "Bot Token", 
            placeholder="Enter your Telegram bot token",
            type="password"
        )
        
        if st.button("Update Bot Token"):
            if bot_token:
                # Update .env file
                try:
                    with open('.env', 'r') as f:
                        env_content = f.read()
                    
                    # Replace token
                    new_content = env_content.replace(
                        'TELEGRAM_BOT_TOKEN=your_telegram_bot_token_here',
                        f'TELEGRAM_BOT_TOKEN={bot_token}'
                    )
                    
                    with open('.env', 'w') as f:
                        f.write(new_content)
                    
                    st.success("✅ Bot token updated! Restart the application.")
                    
                except Exception as e:
                    st.error(f"❌ Error updating token: {str(e)}")
            else:
                st.error("Please enter a valid bot token")
    
    with st.expander("🎯 Government Schemes"):
        st.markdown("""
        **Available Schemes:**
        - 🌾 PM-KISAN (Farmer Income Support)
        - 🛡️ Pradhan Mantri Fasal Bima Yojana (Crop Insurance)
        - 🏥 Ayushman Bharat (Health Insurance)
        - 👴 PM Kisan Maandhan Yojana (Farmer Pension)
        - 🌊 State Disaster Response Fund (Disaster Relief)
        """)
    
    with st.expander("🔧 System Logs"):
        st.code("""
[INFO] JanSetu system initialized
[INFO] Database schema created
[INFO] Gemini API configured
[INFO] Waiting for Telegram bot token...
        """)

with col2:
    st.header("🎤 Voice Processing Demo")
    
    # Audio upload demo
    st.subheader("Test Audio Processing")
    
    uploaded_file = st.file_uploader(
        "Upload Voice Message", 
        type=['wav', 'mp3', 'ogg', 'oga'],
        help="Upload a voice message to test Gemini processing"
    )
    
    if uploaded_file:
        st.audio(uploaded_file)
        
        if st.button("🤖 Process with Gemini"):
            with st.spinner("Processing audio..."):
                # Mock processing
                import time
                time.sleep(2)
                
                # Mock extracted data
                mock_data = {
                    "name": "राम कुमार",
                    "aadhaar": "1234-5678-9012",
                    "phone": "9876543210",
                    "problem": "Crop Flood Damage",
                    "scheme": "PM-KISAN",
                    "location": "गाँव पटना",
                    "confidence": 0.85
                }
                
                st.success("✅ Audio processed successfully!")
                st.json(mock_data)
    
    # Manual form demo
    st.subheader("📝 Manual Form Demo")
    
    with st.form("manual_form"):
        name = st.text_input("Name / नाम")
        aadhaar = st.text_input("Aadhaar / आधार")
        phone = st.text_input("Phone / फोन")
        problem = st.selectbox(
            "Problem / समस्या",
            ["Crop Damage", "Health Issue", "Pension", "Disaster Relief"]
        )
        
        submitted = st.form_submit_button("🚀 Submit Application")
        
        if submitted:
            if name and aadhaar and phone:
                st.success("✅ Application submitted successfully!")
                st.balloons()
                
                # Mock submission result
                st.info(f"""
                **Submission Details:**
                - Reference: DEMO_{int(datetime.now().timestamp())}
                - Status: Submitted
                - Estimated Processing: 7 days
                """)
            else:
                st.error("❌ Please fill all required fields")

# Footer
st.markdown("---")
st.markdown("""
<div style='text-align: center'>
    <p>🇮🇳 <strong>JanSetu</strong> - Bridging the digital divide, one voice message at a time</p>
    <p><em>Built for Bharat Hackathon 2024</em></p>
</div>
""", unsafe_allow_html=True)

# Auto-refresh every 30 seconds
import time
time.sleep(0.1)  # Small delay to prevent too frequent refreshes