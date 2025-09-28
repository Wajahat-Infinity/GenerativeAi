# from langchain_openai import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser
from langchain_community.llms import Ollama
import streamlit as st
import os
from dotenv import load_dotenv

load_dotenv()

os.environ["LANGCHAIN_TRACING_V2"]="true"
os.environ["LANGCHAIN_API_KEY"]=os.getenv("LANGCHAIN_API_KEY")

## Prompt Template

prompt=ChatPromptTemplate.from_messages(
    [
        ("system","You are a helpful assistant. Please response to the user queries"),
        ("user","Question:{question}")
    ]
)
## streamlit framework

st.title('Langchain Demo With LLAMA2 API')
input_text=st.text_input("Search the topic u want")


available_models = ["dolphin-mistral:latest", "tinyllama:latest", "mistral:latest"]

selected_model = st.sidebar.selectbox(
    "Choose your local model:",
    available_models,
    index=0
)

# Additional model parameters
temperature = st.sidebar.slider("Temperature", 0.0, 1.0, 0.7)
max_length = st.sidebar.slider("Max Length", 100, 2000, 512)

input_text = st.text_input("Ask your question:")


# ollama LLAma2 LLm 
llm=Ollama( model=selected_model,
    temperature=temperature,
    num_predict=max_length  
    )
output_parser=StrOutputParser()
chain=prompt|llm|output_parser

if input_text:
    st.write(chain.invoke({"question":input_text}))