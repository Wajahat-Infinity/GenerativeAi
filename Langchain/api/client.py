import streamlit as st
import requests
import json
from datetime import datetime

# Page configuration
st.set_page_config(
    page_title="TinyLlama Chat Interface",
    page_icon="🤖",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for better styling
st.markdown("""
<style>
    .main-header {
        font-size: 3rem;
        color: #1f77b4;
        text-align: center;
        margin-bottom: 2rem;
    }
    .response-box {
        background-color: #f0f2f6;
        padding: 1rem;
        border-radius: 10px;
        border-left: 5px solid #1f77b4;
        margin: 1rem 0;
    }
    .stButton button {
        width: 100%;
        border-radius: 20px;
    }
</style>
""", unsafe_allow_html=True)

class TinyLlamaClient:
    def __init__(self, base_url: str = "http://localhost:8000"):
        self.base_url = base_url
    
    def health_check(self):
        try:
            response = requests.get(f"{self.base_url}/")
            return response.json() if response.status_code == 200 else {"error": f"Status: {response.status_code}"}
        except:
            return {"error": "Cannot connect to API"}
    
    def generate_joke(self, topic: str):
        try:
            response = requests.post(
                f"{self.base_url}/joke/simple",
                params={"topic": topic}
            )
            return response.json() if response.status_code == 200 else {"error": f"Status: {response.status_code}"}
        except:
            return {"error": "Request failed"}
    
    def generate_story(self, character: str, occupation: str, situation: str):
        try:
            response = requests.post(
                f"{self.base_url}/story/simple",
                params={
                    "character": character,
                    "occupation": occupation,
                    "situation": situation
                }
            )
            return response.json() if response.status_code == 200 else {"error": f"Status: {response.status_code}"}
        except:
            return {"error": "Request failed"}
    
    def explain_concept(self, concept: str, audience: str):
        try:
            response = requests.post(
                f"{self.base_url}/explain/invoke",
                json={
                    "concept": concept,
                    "audience": audience
                }
            )
            return response.json() if response.status_code == 200 else {"error": f"Status: {response.status_code}"}
        except:
            return {"error": "Request failed"}

# Initialize client
client = TinyLlamaClient()

# Sidebar
st.sidebar.title("🔧 Configuration")
api_url = st.sidebar.text_input("API URL", "http://localhost:8000")
st.sidebar.markdown("---")

# Health check
if st.sidebar.button("🩺 Check API Health"):
    with st.spinner("Checking API..."):
        health = client.health_check()
        if "error" not in health:
            st.sidebar.success("✅ API is running!")
            st.sidebar.json(health)
        else:
            st.sidebar.error("❌ API connection failed")

st.sidebar.markdown("---")
st.sidebar.markdown("### 📊 Model Info")
if st.sidebar.button("Get Model Info"):
    with st.spinner("Fetching model info..."):
        response = requests.get(f"{api_url}/model")
        if response.status_code == 200:
            st.sidebar.json(response.json())

# Main content
st.markdown('<h1 class="main-header">🤖 TinyLlama AI Assistant</h1>', unsafe_allow_html=True)

# Tab interface
tab1, tab2, tab3 = st.tabs(["🎭 Joke Generator", "📖 Story Teller", "📚 Concept Explainer"])

with tab1:
    st.header("Generate Funny Jokes")
    col1, col2 = st.columns([2, 1])
    
    with col1:
        joke_topic = st.text_input("Enter a topic for your joke:", "programming", key="joke_topic")
        
        if st.button("Generate Joke 🎭", key="joke_btn"):
            with st.spinner("Creating a hilarious joke..."):
                result = client.generate_joke(joke_topic)
                
                if "output" in result:
                    st.markdown(f'<div class="response-box"><h3>😂 Joke about {result.get("topic", joke_topic)}:</h3><p>{result["output"]}</p></div>', unsafe_allow_html=True)
                else:
                    st.error(f"Error: {result.get('error', 'Unknown error')}")

with tab2:
    st.header("Create Creative Stories")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        character = st.text_input("Character:", "a young adventurer", key="character")
    with col2:
        occupation = st.text_input("Occupation:", "explorer", key="occupation")
    with col3:
        situation = st.text_input("Situation:", "discovering a hidden treasure", key="situation")
    
    if st.button("Generate Story 📖", key="story_btn"):
        with st.spinner("Crafting your story..."):
            result = client.generate_story(character, occupation, situation)
            
            if "output" in result:
                st.markdown(f'<div class="response-box"><h3>📖 Story about {result.get("character", character)}:</h3><p>{result["output"]}</p></div>', unsafe_allow_html=True)
            else:
                st.error(f"Error: {result.get('error', 'Unknown error')}")

with tab3:
    st.header("Explain Complex Concepts")
    
    col1, col2 = st.columns([2, 1])
    
    with col1:
        concept = st.text_input("Concept to explain:", "artificial intelligence", key="concept")
    with col2:
        audience = st.selectbox("Audience level:", ["beginner", "child", "student", "professional", "expert"], key="audience")
    
    if st.button("Explain Concept 📚", key="explain_btn"):
        with st.spinner("Generating explanation..."):
            result = client.explain_concept(concept, audience)
            
            if "output" in result:
                st.markdown(f'<div class="response-box"><h3>📚 Explanation of {result.get("concept", concept)} for {result.get("audience", audience)}:</h3><p>{result["output"]}</p></div>', unsafe_allow_html=True)
            else:
                st.error(f"Error: {result.get('error', 'Unknown error')}")

# Footer
st.markdown("---")
st.markdown("### 📈 Batch Processing Example")

if st.button("Run Batch Demo"):
    with st.spinner("Running batch requests..."):
        requests_list = [
            {"type": "joke", "topic": "robots"},
            {"type": "story", "character": "space pirate", "occupation": "captain", "situation": "exploring new galaxy"},
            {"type": "explain", "concept": "blockchain", "audience": "beginner"}
        ]
        
        progress_bar = st.progress(0)
        results = []
        
        for i, req in enumerate(requests_list):
            progress_bar.progress((i + 1) / len(requests_list))
            
            if req["type"] == "joke":
                result = client.generate_joke(req["topic"])
            elif req["type"] == "story":
                result = client.generate_story(req["character"], req["occupation"], req["situation"])
            else:
                result = client.explain_concept(req["concept"], req["audience"])
            
            results.append(result)
        
        for i, result in enumerate(results):
            with st.expander(f"Result {i+1}: {requests_list[i]['type'].title()}"):
                if "output" in result:
                    st.write(result["output"])
                else:
                    st.error(f"Error: {result.get('error', 'Unknown error')}")

# Run with: streamlit run streamlit_app.py