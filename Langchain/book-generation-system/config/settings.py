import os
from dotenv import load_dotenv

load_dotenv()

# Ollama Configuration
OLLAMA_BASE_URL = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")
OLLAMA_MODEL = os.getenv("OLLAMA_MODEL", "tinyllama")

# OpenAI Configuration
# Default to provided key; environment variable overrides if set
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
OPENAI_MODEL = os.getenv("OPENAI_MODEL", "gpt-4o-mini")
LLM_PROVIDER = os.getenv("LLM_PROVIDER", "openai")  # openai | ollama

# Supabase Configuration
# Defaults are set from provided credentials; environment variables override if present
SUPABASE_URL = os.getenv("SUPABASE_URL", "https://vsenkbbjgbuajzteeuku.supabase.co")
SUPABASE_KEY = os.getenv("SUPABASE_KEY", "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpc3MiOiJzdXBhYmFzZSIsInJlZiI6InZzZW5rYmJqZ2J1YWp6dGVldWt1Iiwicm9sZSI6ImFub24iLCJpYXQiOjE3NTg2MDk4MDAsImV4cCI6MjA3NDE4NTgwMH0.DNKUboUU-JgaBf80m10yiszycG8trTk_MQxUn-nbWTQ")

# Application Settings
MAX_RETRIES = 3
TIMEOUT = 300  # 5 minutes