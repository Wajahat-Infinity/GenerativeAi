from langchain.chat_models import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser
from langchain.llms import HuggingFaceHub

import os
import streamlit as st
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Retrieve API token from .env
huggingface_api_token = os.getenv("HUGGINGFACEHUB_API_TOKEN")
if not huggingface_api_token:
    st.error("HuggingFace API token is missing. Please check your .env file.")

# Initialize HuggingFace model
try:
    llm = HuggingFaceHub(
        repo_id="google/flan-t5-large",  # Replace with your model's repo_id
        huggingfacehub_api_token=huggingface_api_token,  # Ensure this token is set in your .env file
        task="text2text-generation"  # Set the correct task
    )
except Exception as e:
    st.error(f"Error initializing HuggingFace model: {e}")

# Prompt Template
prompt = ChatPromptTemplate.from_messages([
    ("system", "You are a helpful assistant. Please respond to the user queries"),
    ("user", "Question:{question}")
])

# Streamlit framework
st.title('LangChain Demo with Multiple LLM Options')
st.sidebar.header("Configuration")

# Model selection
model_option = st.sidebar.radio(
    "Choose AI Model:",
    ["HuggingFace (Free)", "OpenAI (Requires API Key)"],
    index=0  # Default to HuggingFace
)

# HuggingFace model selection
if model_option == "HuggingFace (Free)":
    hf_model = st.sidebar.selectbox(
        "HuggingFace Model:",
        [
            "google/flan-t5-large",
            "microsoft/DialoGPT-large", 
            "facebook/blenderbot-400M-distill",
            "tiiuae/falcon-7b-instruct"
        ],
        index=0
    )
    
    # Optional: HuggingFace token input
    hf_token = st.sidebar.text_input(
        "HuggingFace Token (optional):", 
        type="password",
        help="Get free token from https://huggingface.co/settings/tokens"
    )
    
    if hf_token:
        os.environ["HUGGINGFACEHUB_API_TOKEN"] = hf_token

# OpenAI configuration (commented but available)
elif model_option == "OpenAI (Requires API Key)":
    openai_api_key = st.sidebar.text_input(
        "OpenAI API Key:", 
        type="password",
        value=os.getenv("OPENAI_API_KEY", ""),
        help="Get from https://platform.openai.com/api-keys"
    )
    
    if openai_api_key:
        os.environ["OPENAI_API_KEY"] = openai_api_key
    
    openai_model = st.sidebar.selectbox(
        "OpenAI Model:",
        ["gpt-3.5-turbo", "gpt-4", "gpt-4-turbo"],
        index=0
    )

# Initialize the LLM chain
def get_llm_chain():
    if model_option == "HuggingFace (Free)":
        try:
            llm = HuggingFaceHub(
                repo_id=hf_model,
                huggingfacehub_api_token=os.getenv("HUGGINGFACEHUB_API_TOKEN"),  # Ensure this token is set in your .env file
                task="text2text-generation",  # Set the correct task
                model_kwargs={
                    "temperature": 0.7,
                    "max_length": 512,
                    "max_new_tokens": 256
                }
            )
        except Exception as e:
            st.error(f"Error initializing HuggingFace model: {str(e)}")
            st.info("You might need to set a HuggingFace token in the sidebar")
            return None
    
    else:  # OpenAI option
        if not os.environ.get("OPENAI_API_KEY"):
            st.error("OpenAI API key is required. Please enter it in the sidebar.")
            return None
        
        try:
            llm = ChatOpenAI(model=openai_model)
        except Exception as e:
            st.error(f"Error initializing OpenAI model: {str(e)}")
            return None
    
    # Create the chain
    return prompt | llm | StrOutputParser()

# Main input area
input_text = st.text_input("Ask your question:")
chain = get_llm_chain()

if input_text and chain:
    with st.spinner("Generating response..."):
        try:
            response = chain.invoke({'question': input_text})
            st.success("Response:")
            st.write(response)
        except Exception as e:
            st.error(f"Error generating response: {str(e)}")
            if model_option == "HuggingFace (Free)":
                st.info("You might need to add a HuggingFace token in the sidebar for better access")
            else:
                st.info("Please check your OpenAI API key")

# Instructions section
with st.expander("Setup Instructions"):
    st.markdown("""
    ### For HuggingFace Models:
    1. Create a free account at [HuggingFace](https://huggingface.co/join)
    2. Get your API token from [Settings > Tokens](https://huggingface.co/settings/tokens)
    3. Enter the token in the sidebar (optional but recommended)
    
    ### For OpenAI Models:
    1. Uncomment the OpenAI sections in the code if needed
    2. Get an API key from [OpenAI](https://platform.openai.com/api-keys)
    3. Enter your API key in the sidebar
    
    ### Environment Variables:
    You can also set these in a `.env` file:
    ```
    OPENAI_API_KEY=your_openai_key_here
    HUGGINGFACEHUB_API_TOKEN=your_hf_token_here
    LANGCHAIN_API_KEY=your_langchain_key_here
    ```
    """)

# Display current configuration
st.sidebar.info(f"Current model: {model_option}")