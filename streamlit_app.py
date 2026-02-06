#!/usr/bin/env python3
"""
Sebastian's AI Prospector - Streamlit UI Edition (Production Ready)
Uses FREE Groq API (llama-3.1-8b-instant)
"""

import streamlit as st
from groq import Groq
import requests
from bs4 import BeautifulSoup
import os
import csv
from datetime import datetime
from urllib.parse import urlparse

# Page Config
st.set_page_config(
    page_title="Sebastian's AI Prospector",
    page_icon="🎯",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ============================================================================
# SESSION STATE INITIALIZATION - Prevents KeyError on app rerun
# ============================================================================
def init_session_state():
    """Initialize all session state variables"""
    if 'api_key' not in st.session_state:
        st.session_state.api_key = ""
    if 'results' not in st.session_state:
        st.session_state.results = []
    if 'current_analysis' not in st.session_state:
        st.session_state.current_analysis = None
    if 'error_log' not in st.session_state:
        st.session_state.error_log = []

init_session_state()

# ============================================================================
# VALIDATION & UTILITY FUNCTIONS
# ============================================================================
def is_valid_url(url: str) -> bool:
    """Validate URL format"""
    try:
        result = urlparse(url)
        return all([result.scheme, result.netloc])
    except:
        return False

def sanitize_filename(url: str) -> str:
    """Convert URL to safe filename"""
    from urllib.parse import quote
    return quote(url.replace("https://", "").replace("http://", ""), safe='')

def get_output_path(filename: str) -> str:
    """Get cross-platform output path using os.path"""
    home_dir = os.path.expanduser("~")
    output_dir = os.path.join(home_dir, "Documents", "SebastianAI_Results")
    
    # Create directory if it doesn't exist
    if not os.path.exists(output_dir):
        try:
            os.makedirs(output_dir)
        except Exception as e:
            # Fallback to temp directory
            output_dir = os.path.join(home_dir, ".sebastianai_temp")
            os.makedirs(output_dir, exist_ok=True)
    
    return os.path.join(output_dir, filename)

# ============================================================================
# SCRAPING WITH GRACEFUL ERROR HANDLING
# ============================================================================
def fetch_site_data(url: str) -> dict:
    """
    Scrape website with User-Agent to avoid blocks
    Returns: {"success": bool, "data": str, "error": str}
    """
    if not is_valid_url(url):
        return {
            "success": False,
            "data": "",
            "error": f"Invalid URL format: {url}"
        }
    
    headers = {
        'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
    }
    
    try:
        response = requests.get(url, headers=headers, timeout=10)
        response.raise_for_status()
        
        soup = BeautifulSoup(response.text, 'html.parser')
        
        # Remove noise elements
        for element in soup(['script', 'style', 'nav', 'footer', 'header', 'iframe', 'noscript']):
            element.decompose()
        
        text = soup.get_text(separator=' ', strip=True)
        
        if not text or len(text.strip()) < 100:
            return {
                "success": False,
                "data": "",
                "error": "Website content too thin (less than 100 characters)"
            }
        
        return {
            "success": True,
            "data": text[:5000],  # First 5k chars
            "error": None
        }
        
    except requests.exceptions.Timeout:
        return {
            "success": False,
            "data": "",
            "error": f"Timeout: Website took too long to respond (>10s)"
        }
    except requests.exceptions.ConnectionError:
        return {
            "success": False,
            "data": "",
            "error": f"Connection failed: Unable to reach {url}"
        }
    except requests.exceptions.HTTPError as e:
        return {
            "success": False,
            "data": "",
            "error": f"HTTP Error {e.response.status_code}: {url}"
        }
    except Exception as e:
        return {
            "success": False,
            "data": "",
            "error": f"Unexpected error: {str(e)}"
        }

# ============================================================================
# AI ANALYSIS WITH GRACEFUL ERROR HANDLING
# ============================================================================
def analyze_with_groq(content: str, api_key: str) -> dict:
    """
    Analyze website content with Groq
    Returns: {"success": bool, "data": str, "error": str}
    """
    try:
        client = Groq(api_key=api_key)
        
        response = client.chat.completions.create(
            model="llama-3.1-8b-instant",
            messages=[
                {
                    "role": "system",
                    "content": """You are an expert sales intelligence agent. Analyze the company website and provide:
1. Industry
2. Core Service
3. Customer Pain Point
4. Personalized cold email opener (1 sentence, non-generic, sounds like a peer)

Format as JSON with keys: industry, service, pain_point, email_opener, confidence_score (1-10)"""
                },
                {
                    "role": "user",
                    "content": f"Analyze this company website and generate a sales line:\n\n{content}"
                }
            ],
            temperature=0.7,
            max_tokens=500
        )
        
        result = response.choices[0].message.content
        return {
            "success": True,
            "data": result,
            "tokens_used": response.usage.total_tokens,
            "error": None
        }
        
    except Exception as e:
        error_msg = str(e)
        if "API key" in error_msg or "authentication" in error_msg.lower():
            error_detail = "Invalid or expired Groq API key"
        elif "rate_limit" in error_msg.lower():
            error_detail = "Rate limit exceeded. Please wait a moment."
        else:
            error_detail = f"AI Analysis failed: {error_msg}"
        
        return {
            "success": False,
            "data": "",
            "tokens_used": 0,
            "error": error_detail
        }

# ============================================================================
# CSV EXPORT WITH PROPER PATH HANDLING
# ============================================================================
def export_to_csv(results: list) -> str:
    """Export results to CSV with proper path handling"""
    try:
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"prospector_results_{timestamp}.csv"
        filepath = get_output_path(filename)
        
        if not results:
            return None
        
        with open(filepath, 'w', newline='', encoding='utf-8') as f:
            writer = csv.DictWriter(f, fieldnames=results[0].keys())
            writer.writeheader()
            writer.writerows(results)
        
        return filepath
    except Exception as e:
        st.error(f"Failed to save CSV: {str(e)}")
        return None
# ============================================================================
# MAIN APP UI
# ============================================================================
st.title("🎯 Sebastian's AI Prospector")
st.subheader("Production-Ready Lead Intelligence System")

# Sidebar Configuration
with st.sidebar:
    st.title("⚙️ Configuration")
    st.session_state.api_key = st.text_input("Enter Groq API Key", type="password", value=st.session_state.api_key)
    
    st.divider()
    
    st.markdown("""
    **Get your FREE key:**
    https://console.groq.com/keys
    
    **Why Groq?**
    - ✅ Completely FREE
    - ⚡ 10x faster than OpenAI
    - 🔓 No rate limits
    """)
    
    if st.session_state.results:
        st.divider()
        st.markdown(f"### 📊 Session Stats")
        st.metric("Total Analyzed", len(st.session_state.results))
        st.metric("Successful", sum(1 for r in st.session_state.results if r.get("success")))

# Main Content
if not st.session_state.api_key:
    st.warning("👈 Enter your Groq API Key in the sidebar to get started")
    st.info("No credit card required. Completely FREE.")
else:
    # Instructions
    st.markdown("""
    ### How It Works:
    1. **Paste URL** - Enter a company website
    2. **AI Analyzes** - Groq extracts industry, services, pain points
    3. **Get Results** - Personalized cold email opener ready to send
    """)
    
    st.divider()
    
    # Input Section
    col1, col2 = st.columns([4, 1])
    
    with col1:
        url = st.text_input(
            "🔗 Enter company website:",
            placeholder="https://example.com",
            key="url_input"
        )
    
    with col2:
        generate_button = st.button("🚀 Analyze", use_container_width=True, type="primary")
    
    # Process URL
    if generate_button:
        if not url:
            st.warning("⚠️ Please enter a URL")
        else:
            # Scrape with error handling
            with st.spinner("🔍 Fetching website content..."):
                scrape_result = fetch_site_data(url)
            
            if not scrape_result["success"]:
                st.error(f"❌ Scraping failed: {scrape_result['error']}")
                st.session_state.error_log.append({
                    "url": url,
                    "error": scrape_result["error"],
                    "timestamp": datetime.now().isoformat()
                })
            else:
                # Analyze with error handling
                with st.spinner("🤖 Analyzing with Groq..."):
                    analysis_result = analyze_with_groq(scrape_result["data"], st.session_state.api_key)
                
                if not analysis_result["success"]:
                    st.error(f"❌ Analysis failed: {analysis_result['error']}")
                    st.session_state.error_log.append({
                        "url": url,
                        "error": analysis_result["error"],
                        "timestamp": datetime.now().isoformat()
                    })
                else:
                    # Success! Store and display results
                    st.success("✅ Analysis Complete!")
                    
                    result_data = {
                        "url": url,
                        "analysis": analysis_result["data"],
                        "tokens_used": analysis_result["tokens_used"],
                        "success": True,
                        "timestamp": datetime.now().isoformat()
                    }
                    st.session_state.results.append(result_data)
                    st.session_state.current_analysis = result_data
                    
                    # Display Results
                    st.divider()
                    st.markdown("### 📊 Intelligence Report")
                    st.code(analysis_result["data"], language="json")
                    
                    st.divider()
                    st.markdown("### 📝 Copy-Paste Ready:")
                    st.text_area(
                        "Full Analysis:",
                        value=analysis_result["data"],
                        height=150,
                        disabled=True,
                        key="results_textarea"
                    )
                    
                    st.caption(f"⚡ Tokens: {analysis_result['tokens_used']} | Groq (FREE & INSTANT)")
    
    # Export Section
    if st.session_state.results:
        st.divider()
        st.markdown("### 📥 Export Results")
        
        col1, col2, col3 = st.columns(3)
        
        with col1:
            if st.button("💾 Export to CSV", use_container_width=True):
                csv_path = export_to_csv(st.session_state.results)
                if csv_path:
                    st.success(f"✅ Saved to: {csv_path}")
        
        with col2:
            if st.button("🗑️ Clear Results", use_container_width=True):
                st.session_state.results = []
                st.session_state.current_analysis = None
                st.rerun()
        
        with col3:
            if st.button("📋 View All", use_container_width=True):
                with st.expander("All Analyses"):
                    for i, result in enumerate(st.session_state.results, 1):
                        st.write(f"**{i}. {result['url']}**")
                        st.code(result['analysis'], language="json")
