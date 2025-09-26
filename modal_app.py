import shlex
import subprocess
from pathlib import Path
import os
from dotenv import load_dotenv

import modal

# Load local .env
load_dotenv()

# Path to your local Streamlit script
streamlit_script_local_path = Path(__file__).parent / "streamlit_app.py"
streamlit_script_remote_path = "/root/streamlit_app.py"

# Create Modal image with required dependencies
image = (
    modal.Image.debian_slim(python_version="3.13")
    .uv_pip_install(
        "streamlit",
        "supabase",
        "pandas",
        "plotly",
        "python-dotenv"
    )
    .add_local_file(streamlit_script_local_path, streamlit_script_remote_path)
)

# Top-level app object (must be named "app")
app = modal.App(name="pdf-collector-ui", image=image)

if not streamlit_script_local_path.exists():
    raise RuntimeError("Streamlit script not found at {}".format(streamlit_script_local_path))

# Web server function
@app.function(
    allow_concurrent_inputs=10,
    secrets=[modal.Secret.from_name("custom-secret")]
)
@modal.web_server(port=8000)
def run():
    target = shlex.quote(streamlit_script_remote_path)
    cmd = f"streamlit run {target} --server.port 8000 --server.enableCORS=false --server.enableXsrfProtection=false"

    # Include environment variables for Supabase
    env_vars = dict(os.environ)
    if os.getenv("SUPABASE_KEY"):
        env_vars["SUPABASE_KEY"] = os.getenv("SUPABASE_KEY")
    if os.getenv("SUPABASE_URL"):
        env_vars["SUPABASE_URL"] = os.getenv("SUPABASE_URL")

    # Run Streamlit
    subprocess.Popen(cmd, shell=True, env=env_vars)
