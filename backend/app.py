import os
from html import escape

from flask import Flask
from supabase import create_client, Client
from postgrest import APIError
from dotenv import load_dotenv

load_dotenv()

app = Flask(__name__)


def create_supabase_client() -> Client:
    supabase_url = os.environ.get("SUPABASE_URL")
    supabase_key = os.environ.get("SUPABASE_PUBLISHABLE_KEY")

    if not supabase_url or not supabase_key:
        missing = [
            name
            for name, value in (
                ("SUPABASE_URL", supabase_url),
                ("SUPABASE_PUBLISHABLE_KEY", supabase_key),
            )
            if not value
        ]
        raise RuntimeError(
            f"Missing required environment variable(s): {', '.join(missing)}"
        )

    return create_client(supabase_url, supabase_key)


supabase: Client = create_supabase_client()


@app.get("/health")
def health():
    return {"status": "ok"}


@app.route('/')
def index():
    try:
        response = supabase.table('users').select("*").execute()
    except APIError as error:
        app.logger.exception("Failed to load users from Supabase")
        return f'<p>Error loading users: {escape(error.message)}</p>', 500

    users = response.data

    html = '<h1>users</h1><ul>'
    for user in users:
        html += f'<li>{escape(str(user.get("email", "")))}</li>'
    html += '</ul>'

    return html


if __name__ == '__main__':
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", "5000")))
