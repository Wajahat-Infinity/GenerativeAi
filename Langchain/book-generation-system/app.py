import streamlit as st
import pandas as pd
from modules.book_generator import BookGenerator
from modules.file_processor import FileProcessor
from config.settings import LLM_PROVIDER, SUPABASE_URL as CFG_SUPABASE_URL, SUPABASE_KEY as CFG_SUPABASE_KEY, OPENAI_API_KEY as CFG_OPENAI_KEY
import tempfile
import os

st.set_page_config(page_title="Automated Book Generator", page_icon="📚", layout="wide")

st.title("📚 Automated Book Generation System")
st.markdown("Generate complete books using OpenAI GPT (default) or local Ollama")

# Initialize components
book_gen = BookGenerator()

# Sidebar configuration
st.sidebar.header("Configuration")
st.sidebar.info(f"Configured LLM provider: {LLM_PROVIDER}")

# Quick credential override (helps avoid Invalid URL if env not set)
with st.sidebar.expander("Connections"):
    supa_url = st.text_input("Supabase URL", value=CFG_SUPABASE_URL, key="supa_url")
    supa_key = st.text_input("Supabase Anon Key", value=CFG_SUPABASE_KEY, key="supa_key", type="password")
    openai_key = st.text_input("OpenAI API Key", value=CFG_OPENAI_KEY, key="openai_key", type="password")
    if st.button("Apply & Reload"):
        os.environ["SUPABASE_URL"] = supa_url
        os.environ["SUPABASE_KEY"] = supa_key
        os.environ["OPENAI_API_KEY"] = openai_key
        st.success("Configuration applied. Reloading...")
        st.rerun()

# Main interface
tab1, tab2, tab3 = st.tabs(["Single Book", "Batch Processing", "Status Monitor"])

with tab1:
    st.header("Generate Single Book")
    
    col1, col2 = st.columns(2)
    
    with col1:
        title = st.text_input("Book Title", placeholder="Enter book title...")
        notes = st.text_area("Initial Notes", placeholder="Enter your notes and ideas...")
        
        if st.button("Generate Book", type="primary"):
            if title and notes:
                with st.spinner("Generating your book... This may take a while."):
                    try:
                        result = book_gen.process_book_project(title, notes)
                        
                        st.success("Book generated successfully!")
                        
                        with st.expander("View Outline"):
                            st.write(result["outline"])
                        
                        with st.expander("View Chapters"):
                            for chapter in result["chapters"]:
                                st.subheader(f"Chapter {chapter['number']}")
                                st.write(chapter['content'][:500] + "...")
                        
                        # Download option
                        st.download_button(
                            label="Download Book as TXT",
                            data=result["final_book"],
                            file_name=f"{title.replace(' ', '_')}.txt",
                            mime="text/plain"
                        )
                        
                    except Exception as e:
                        st.error(f"Error generating book: {str(e)}")
            else:
                st.warning("Please enter both title and notes")

with tab2:
    st.header("Batch Process Multiple Books")
    
    uploaded_file = st.file_uploader("Upload Excel file", type=['xlsx', 'xls'])
    
    if uploaded_file:
        # Save uploaded file temporarily
        with tempfile.NamedTemporaryFile(delete=False, suffix='.xlsx') as tmp_file:
            tmp_file.write(uploaded_file.getvalue())
            tmp_path = tmp_file.name
        
        try:
            books_data = FileProcessor.read_excel_file(tmp_path)
            st.success(f"Loaded {len(books_data)} books")
            
            for i, book_data in enumerate(books_data):
                st.write(f"Book {i+1}: {book_data.get('title', 'No title')}")
            
            if st.button("Process All Books"):
                progress_bar = st.progress(0)
                status_text = st.empty()
                
                for i, book_data in enumerate(books_data):
                    status_text.text(f"Processing book {i+1}/{len(books_data)}: {book_data.get('title')}")
                    
                    try:
                        result = book_gen.process_book_project(
                            book_data.get('title', 'Untitled'),
                            book_data.get('notes', '')
                        )
                        st.success(f"Completed: {book_data.get('title')}")
                    except Exception as e:
                        st.error(f"Failed: {book_data.get('title')} - {str(e)}")
                    
                    progress_bar.progress((i + 1) / len(books_data))
                
                status_text.text("Batch processing completed!")
        
        finally:
            os.unlink(tmp_path)

with tab3:
    st.header("System Status")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        # Show actual in-use provider (OpenAI with fallback logic)
        in_use = getattr(book_gen, 'current_provider', LLM_PROVIDER)
        st.metric("LLM Provider (in use)", in_use)
    
    with col2:
        st.metric("Supabase Status", "Connected" if book_gen.supabase else "Disconnected")
    
    with col3:
        st.metric("Model", "Auto")
    
    # Health check
    if st.button("Check System Health"):
        try:
            # Test LLM connection
            result = book_gen.llm.generate_text("Health check: respond with OK", max_tokens=10)
            st.success("✅ LLM is reachable")
        except Exception as e:
            st.error(f"❌ LLM connection failed: {str(e)}")

# Instructions
with st.expander("Setup Instructions"):
    st.markdown("""
    ## Setup Steps:
    
    1. **Set up Supabase**:
       - Create account at supabase.com
       - Create new project
       - Get URL and API key
       - Set environment variables:
         ```
         SUPABASE_URL=your_supabase_url
         SUPABASE_KEY=your_supabase_key
         ```
    
    2. **OpenAI (default)**:
       - Set `OPENAI_API_KEY` in environment or keep the default in settings
       - Optionally set `OPENAI_MODEL` and `LLM_PROVIDER=openai`

    3. **Run this application**:
       ```bash
       streamlit run app.py
       ```
    
    ## Excel File Format:
    Create an Excel file with columns:
    - `title`: Book title
    - `notes`: Initial notes and ideas
    """)

# Footer
st.markdown("---")
st.markdown("Built with TinyLlama via Ollama • Automated Book Generation System")