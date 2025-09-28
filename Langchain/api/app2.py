from fastapi import FastAPI, HTTPException
from langchain.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser
from dotenv import load_dotenv
import uvicorn 
import os
from langchain_community.llms import Ollama
from pydantic import BaseModel
from typing import Dict, Any

load_dotenv() 

# Set Ollama environment variables
os.environ["OLLAMA_API_URL"] = os.getenv("OLLAMA_API_URL", "http://localhost:11434")
os.environ["OLLAMA_API_KEY"] = os.getenv("OLLAMA_API_KEY", "")

app = FastAPI(
    title="TinyLlama API",
    description="An API to demonstrate Langchain with TinyLlama model",
    version="1.0.0"
)

# Initialize the Ollama model with tinyllama
llm = Ollama(model="tinyllama", temperature=0.7)

# First prompt: Joke generator
joke_prompt = ChatPromptTemplate.from_template("Tell me a funny joke about {topic}")
joke_chain = joke_prompt | llm | StrOutputParser()

# Second prompt: Story generator
story_prompt = ChatPromptTemplate.from_template(
    "Write a short creative story (2-3 paragraphs) about {character} who is a {occupation}. "
    "The story should involve {situation}."
)
story_chain = story_prompt | llm | StrOutputParser()

# Third prompt: Explanation generator
explain_prompt = ChatPromptTemplate.from_template(
    "Explain the concept of {concept} in simple terms for a {audience}. "
    "Use analogies and keep it under 150 words."
)
explain_chain = explain_prompt | llm | StrOutputParser()

# Pydantic models for request validation
class JokeRequest(BaseModel):
    topic: str = "programming"

class StoryRequest(BaseModel):
    character: str = "a young adventurer"
    occupation: str = "explorer"
    situation: str = "discovering a hidden treasure"

class ExplainRequest(BaseModel):
    concept: str = "artificial intelligence"
    audience: str = "beginner"

# Traditional FastAPI endpoints (avoiding LangServe compatibility issues)
@app.post("/joke/invoke")
async def invoke_joke(request: JokeRequest):
    """Generate a joke about a specific topic"""
    try:
        response = joke_chain.invoke({"topic": request.topic})
        return {"output": response, "topic": request.topic}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error generating joke: {str(e)}")

@app.post("/story/invoke")
async def invoke_story(request: StoryRequest):
    """Generate a short story"""
    try:
        response = story_chain.invoke({
            "character": request.character,
            "occupation": request.occupation,
            "situation": request.situation
        })
        return {
            "output": response,
            "character": request.character,
            "occupation": request.occupation,
            "situation": request.situation
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error generating story: {str(e)}")

@app.post("/explain/invoke")
async def invoke_explain(request: ExplainRequest):
    """Explain a concept simply"""
    try:
        response = explain_chain.invoke({
            "concept": request.concept,
            "audience": request.audience
        })
        return {
            "output": response,
            "concept": request.concept,
            "audience": request.audience
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error generating explanation: {str(e)}")

# Simple test endpoint without complex input validation
@app.post("/joke/simple")
async def simple_joke(topic: str = "programming"):
    """Simple joke endpoint with query parameter"""
    try:
        response = joke_chain.invoke({"topic": topic})
        return {"output": response, "topic": topic}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error generating joke: {str(e)}")

@app.post("/story/simple")
async def simple_story(
    character: str = "a young adventurer",
    occupation: str = "explorer", 
    situation: str = "discovering a hidden treasure"
):
    """Simple story endpoint with query parameters"""
    try:
        response = story_chain.invoke({
            "character": character,
            "occupation": occupation,
            "situation": situation
        })
        return {
            "output": response,
            "character": character,
            "occupation": occupation,
            "situation": situation
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error generating story: {str(e)}")

# Health check endpoint
@app.get("/")
async def root():
    return {
        "message": "TinyLlama API is running!",
        "available_endpoints": [
            "POST /joke/invoke - Generate jokes (JSON body)",
            "POST /story/invoke - Generate short stories (JSON body)", 
            "POST /explain/invoke - Explain concepts simply (JSON body)",
            "POST /joke/simple?topic=robots - Generate jokes (query params)",
            "POST /story/simple?character=space pirate&occupation=captain - Generate stories (query params)"
        ],
        "model": "tinyllama"
    }

# Model info endpoint
@app.get("/model")
async def model_info():
    return {
        "model": "tinyllama",
        "temperature": 0.7,
        "api_url": os.environ.get("OLLAMA_API_URL")
    }

if __name__ == "__main__":
    uvicorn.run(app, host="localhost", port=8000)