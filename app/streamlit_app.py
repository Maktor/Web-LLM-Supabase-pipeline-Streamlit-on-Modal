import os
import modal

image = (
    modal.Image.debian_slim()
    .pip_install_from_requirements("requirements.txt")
    .pip_install("fastapi")
)

app = modal.App("web-llm-supabase-streamlit")

env = {
    "OPENAI_BASE_URL": os.environ.get("OPENAI_BASE_URL", ""),
    "OPENAI_API_KEY": os.environ.get("OPENAI_API_KEY", ""),
    "OPENAI_DEPLOYMENT": os.environ.get("OPENAI_DEPLOYMENT", "gpt-4o"),
    "SUPABASE_URL": os.environ.get("SUPABASE_URL", ""),
    "SUPABASE_ANON_KEY": os.environ.get("SUPABASE_ANON_KEY", ""),
}

@app.function(image=image, secrets=[modal.Secret.from_dict(env)], min_containers=1)
@modal.fastapi_endpoint()
def web():
    from modal import web_server
    return web_server.run(
        cmd=[
            "streamlit", "run", "app/streamlit_app.py",
            "--server.port", "$PORT",
            "--server.address", "0.0.0.0",
        ],
        timeout=0,
    )
