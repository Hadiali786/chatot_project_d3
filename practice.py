import os
import streamlit as st
from dotenv import load_dotenv
import groq
import time
import json

# Load environment
load_dotenv()

# Page configuration with awesome styling
st.set_page_config(
    page_title="AI Chat Pro", 
    page_icon="🚀",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for better styling
st.markdown("""
<style>
    .main-header {
        font-size: 3rem;
        background: linear-gradient(45deg, #FF6B6B, #4ECDC4, #45B7D1);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        text-align: center;
        margin-bottom: 2rem;
    }
    .feature-card {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        padding: 1rem;
        border-radius: 10px;
        color: white;
        margin: 0.5rem 0;
    }
    .stat-card {
        background: #2E3440;
        padding: 1rem;
        border-radius: 10px;
        color: white;
        text-align: center;
    }
    .setting-changed {
        border: 2px solid #4ECDC4;
        border-radius: 10px;
        padding: 0.5rem;
        background: #2E3440;
    }
</style>
""", unsafe_allow_html=True)

# Initialize session state
if "messages" not in st.session_state:
    st.session_state.messages = []
if "total_tokens" not in st.session_state:
    st.session_state.total_tokens = 0
if "chat_started" not in st.session_state:
    st.session_state.chat_started = time.time()
if "last_settings" not in st.session_state:
    st.session_state.last_settings = {}
if "regenerate" not in st.session_state:
    st.session_state.regenerate = False

# Header
st.markdown('<h1 class="main-header">🤖 AI Chat Pro</h1>', unsafe_allow_html=True)

# Sidebar with enhanced controls
with st.sidebar:
    st.markdown("### ⚙ Model Settings")
    
    # Model selection
    model_options = {
        "Llama 3.1 8B Instant": "llama-3.1-8b-instant",
        "Llama 3.1 70B Versatile": "llama-3.1-70b-versatile", 
        "Mixtral 8x7B": "mixtral-8x7b-32768",
        "Gemma 7B": "gemma-7b-it"
    }
    selected_model = st.selectbox(
        "🤖 Select Model:",
        options=list(model_options.keys()),
        index=0
    )
    
    # Temperature control
    temperature = st.slider(
        "🌡 Temperature:",
        min_value=0.0,
        max_value=1.0,
        value=0.7,
        step=0.1,
        help="Lower = more deterministic, Higher = more creative"
    )
    
    # Token controls
    st.markdown("### 📊 Token Settings")
    max_tokens = st.slider(
        "🔢 Max Tokens:",
        min_value=50,
        max_value=2000,
        value=500,
        step=50,
        help="Maximum length of response"
    )
    
    # Advanced settings
    with st.expander("⚡ Advanced Settings"):
        top_p = st.slider(
            "🎯 Top P:",
            min_value=0.1,
            max_value=1.0,
            value=1.0,
            step=0.1,
            help="Nucleus sampling parameter"
        )
        
        frequency_penalty = st.slider(
            "🔄 Frequency Penalty:",
            min_value=-2.0,
            max_value=2.0,
            value=0.0,
            step=0.1,
            help="Reduce repetition in responses"
        )
        
        presence_penalty = st.slider(
            "💡 Presence Penalty:", 
            min_value=-2.0,
            max_value=2.0,
            value=0.0,
            step=0.1,
            help="Encourage new topics"
        )
    
    st.markdown("---")
    
    # Check if settings changed
    current_settings = {
        "model": selected_model,
        "temperature": temperature,
        "max_tokens": max_tokens,
        "top_p": top_p,
        "frequency_penalty": frequency_penalty,
        "presence_penalty": presence_penalty
    }
    
    settings_changed = current_settings != st.session_state.last_settings
    if settings_changed and st.session_state.last_settings:
        st.markdown('<div class="setting-changed">⚡ Settings Changed - Will apply to next message</div>', unsafe_allow_html=True)
    
    st.session_state.last_settings = current_settings
    
    # Chat management
    st.markdown("### 💬 Chat Management")
    
    col1, col2 = st.columns(2)
    with col1:
        if st.button("🗑 Clear Chat", use_container_width=True):
            st.session_state.messages = []
            st.session_state.total_tokens = 0
            st.session_state.chat_started = time.time()
            st.rerun()
    
    with col2:
        if st.button("🔄 Regenerate Last", use_container_width=True, disabled=len(st.session_state.messages) == 0):
            if len(st.session_state.messages) > 0 and st.session_state.messages[-1]["role"] == "user":
                st.session_state.regenerate = True
                st.rerun()
    
    # Export chat
    if st.button("💾 Export Chat", use_container_width=True):
        if st.session_state.messages:
            chat_text = "\n".join([f"{msg['role']}: {msg['content']}" for msg in st.session_state.messages])
            st.download_button(
                label="Download Chat",
                data=chat_text,
                file_name=f"chat_export_{time.strftime('%Y%m%d_%H%M%S')}.txt",
                mime="text/plain",
                use_container_width=True
            )
    
    # Quick prompts
    st.markdown("### 🚀 Quick Prompts")
    quick_prompts = [
        "Explain quantum computing",
        "Write a Python function for fibonacci",
        "Tell me a joke", 
        "Help me plan a workout",
        "Explain blockchain technology"
    ]
    
    for prompt in quick_prompts:
        if st.button(prompt, use_container_width=True):
            st.session_state.quick_prompt = prompt
            st.rerun()
    
    st.markdown("---")
    
    # Statistics
    st.markdown("### 📈 Statistics")
    st.markdown(f"""
    <div class="stat-card">
        <h4>💬 Messages</h4>
        <h3>{len(st.session_state.messages)}</h3>
    </div>
    """, unsafe_allow_html=True)
    
    col1, col2 = st.columns(2)
    with col1:
        st.markdown(f"""
        <div class="stat-card">
            <h4>🔤 Total Tokens</h4>
            <h3>{st.session_state.total_tokens}</h3>
        </div>
        """, unsafe_allow_html=True)
    
    with col2:
        chat_duration = int(time.time() - st.session_state.chat_started)
        st.markdown(f"""
        <div class="stat-card">
            <h4>⏱ Duration</h4>
            <h3>{chat_duration}s</h3>
        </div>
        """, unsafe_allow_html=True)
    
    # Current settings display
    st.markdown("### 🎛 Current Settings")
    st.write(f"*Model:* {selected_model}")
    st.write(f"*Temperature:* {temperature}")
    st.write(f"*Max Tokens:* {max_tokens}")

# Main chat area
col1, col2 = st.columns([3, 1])

with col1:
    # Display chat messages with better styling
    for i, message in enumerate(st.session_state.messages):
        if message["role"] == "user":
            st.markdown(f"""
            <div style="display: flex; justify-content: flex-end; margin: 0.5rem 0;">
                <div style="background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); color: white; padding: 1rem; border-radius: 15px 15px 5px 15px; margin: 0.5rem 0; max-width: 80%;">
                    <strong>You:</strong><br>
                    {message["content"]}
                </div>
            </div>
            """, unsafe_allow_html=True)
        else:
            st.markdown(f"""
            <div style="display: flex; justify-content: flex-start; margin: 0.5rem 0;">
                <div style="background: #2E3440; color: white; padding: 1rem; border-radius: 15px 15px 15px 5px; margin: 0.5rem 0; max-width: 80%;">
                    <strong>Assistant:</strong><br>
                    {message["content"]}
                </div>
            </div>
            """, unsafe_allow_html=True)

with col2:
    st.markdown("### 🎯 Features")
    features = [
        "🚀 Multiple AI Models",
        "🌡 Temperature Control", 
        "📊 Token Management",
        "💬 Chat Export",
        "⚡ Quick Prompts",
        "📈 Real-time Stats",
        "🔄 Regenerate Responses",
        "🔧 Live Settings Update"
    ]
    
    for feature in features:
        st.markdown(f'<div class="feature-card">{feature}</div>', unsafe_allow_html=True)

# Handle regeneration
if st.session_state.regenerate and st.session_state.messages:
    st.session_state.regenerate = False
    # Remove the last assistant response if exists
    if len(st.session_state.messages) > 1 and st.session_state.messages[-1]["role"] == "assistant":
        st.session_state.messages.pop()
    # Use the last user message as new prompt
    last_user_message = st.session_state.messages[-1]["content"] if st.session_state.messages[-1]["role"] == "user" else ""
    if last_user_message:
        prompt = last_user_message
    else:
        prompt = None
else:
    # Handle quick prompts
    if "quick_prompt" in st.session_state:
        prompt = st.session_state.quick_prompt
        del st.session_state.quick_prompt
    else:
        prompt = st.chat_input("💭 Ask me anything...")

# Process the prompt
if prompt:
    # Add user message to chat history
    st.session_state.messages.append({"role": "user", "content": prompt})
    
    # Get API key
    api_key = os.getenv("GROQ_API_KEY")
    
    if api_key:
        try:
            # Initialize Groq client
            client = groq.Groq(api_key=api_key)
            
            # Show typing indicator
            with st.spinner("🤔 Thinking..."):
                # Prepare conversation history (last 6 messages for context)
                recent_messages = st.session_state.messages[-6:] if len(st.session_state.messages) > 6 else st.session_state.messages.copy()
                
                # Convert to API format
                messages_for_api = []
                for msg in recent_messages:
                    messages_for_api.append({
                        "role": msg["role"], 
                        "content": msg["content"]
                    })
                
                # Generate response with CURRENT settings
                completion = client.chat.completions.create(
                    model=model_options[selected_model],
                    messages=messages_for_api,
                    temperature=temperature,
                    max_tokens=max_tokens,
                    top_p=top_p,
                    frequency_penalty=frequency_penalty,
                    presence_penalty=presence_penalty,
                    stream=False
                )
                
                response = completion.choices[0].message.content
                
                # Update token count
                if completion.usage:
                    st.session_state.total_tokens += completion.usage.total_tokens
                
                # Add assistant response to chat history
                st.session_state.messages.append({"role": "assistant", "content": response})
                
        except Exception as e:
            error_msg = f"❌ Error: {str(e)}"
            st.error(error_msg)
            # Fallback response
            fallback = f"I encountered an error but I heard you say: '{prompt}'"
            st.session_state.messages.append({"role": "assistant", "content": fallback})
    else:
        # No API key - echo mode with style
        response = f"🔒 API Key not configured. You said: '{prompt}'"
        st.session_state.messages.append({"role": "assistant", "content": response})
    
    st.rerun()

