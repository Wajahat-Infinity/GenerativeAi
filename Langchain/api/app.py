# from fastapi import FastAPI
# from langchain.prompt import ChatPromptTemplate
# from langchain.output_parsers import StrOutputParser
# from langchain.chat_models import ChatOpenAI
# from langchain.chains import LLMChain
# from langserve import add_routes

# from dotenv import load_dotenv
# load_dotenv() 

# import uvicorn 
# import os
# from langchain_community.llms import ollama


# os.environ["OLLAMA_API_URL"]=os.getenv("OLLAMA_API_URL")
# os.environ["OLLAMA_API_KEY"]=os.getenv("OLLAMA_API_KEY")
# # os.environ["OPENAI_API_KEY"]=os.getenv("OPENAI_API_KEY")
# ## Langmith tracking            


# app = FastAPI(
#     title="Langchain with Ollama API",
#     description="An API to demonstrate Langchain with Ollama API",
#     version="1.0.0"
# )

# add_routes(
#     app,
#     ChatOpenAI(),
#     path='/openai'
    
# )
# model= ChatOpenAI

# llm=ollama(model="tiny-llama2",temperature=0.7)

from fastapi import FastAPI
from langchain.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser
from langchain.chains import LLMChain
from langserve import add_routes
from dotenv import load_dotenv
import uvicorn 
import os
from langchain_community.llms import Ollama  # Note: capital 'O' in Ollama

load_dotenv() 

# Set Ollama environment variables
os.environ["OLLAMA_API_URL"] = os.getenv("OLLAMA_API_URL", "http://localhost:11434")
os.environ["OLLAMA_API_KEY"] = os.getenv("OLLAMA_API_KEY", "")  # Usually empty for local Ollama

app = FastAPI(
    title="Langchain with Ollama API",
    description="An API to demonstrate Langchain with Ollama API",
    version="1.0.0"
)

# Initialize the Ollama model with tinyllama
llm = Ollama(model="tinyllama", temperature=0.7)

# Create a simple chain
prompt1 = ChatPromptTemplate.from_template("Tell me a joke about {topic}")
prompt2 = ChatPromptTemplate.from_messages(
    [
        ("system", "You are a helpful assistant. Please respond to the user queries."),
        ("user", "Question: {question}"),
    ]
)
chain = prompt1 | llm | StrOutputParser()
# Add routes
add_routes(
    app,
    chain,
    path='/tinyllama'
)

# Optional: You can keep the OpenAI route if needed, but remove or comment out if not using
# add_routes(
#     app,
#     ChatOpenAI(),
#     path='/openai'
# )

if __name__ == "__main__":
    uvicorn.run(app, host="localhost", port=8000)