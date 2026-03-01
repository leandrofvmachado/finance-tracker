"""Simple authentication for Streamlit app."""
import streamlit as st
import hashlib
import os

# Simple password authentication
# In production, use environment variables or Streamlit secrets
def get_password_hash():
    """Get password hash from environment or use default."""
    password = os.getenv('APP_PASSWORD', 'finance123')  # Change this!
    return hashlib.sha256(password.encode()).hexdigest()

def check_password(password: str) -> bool:
    """Check if password is correct."""
    password_hash = hashlib.sha256(password.encode()).hexdigest()
    return password_hash == get_password_hash()

def show_login():
    """Show login form and return True if authenticated."""
    if 'authenticated' not in st.session_state:
        st.session_state.authenticated = False
    
    if not st.session_state.authenticated:
        st.title("🔐 Acesso Restrito")
        st.info("Este app é privado. Por favor, faça login.")
        
        col1, col2, col3 = st.columns([1, 2, 1])
        with col2:
            password = st.text_input(
                "Senha",
                type="password",
                help="Digite a senha para acessar o app"
            )
            
            if st.button("Entrar", type="primary", use_container_width=True):
                if check_password(password):
                    st.session_state.authenticated = True
                    st.rerun()
                else:
                    st.error("❌ Senha incorreta!")
        
        st.stop()
    
    return True
