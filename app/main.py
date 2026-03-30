from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import HTMLResponse

from app.api.v1.router import router as v1_router
from app.config import settings
from app.core.exceptions import register_exception_handlers
from app.db.session import engine


@asynccontextmanager
async def lifespan(app: FastAPI):
    yield
    await engine.dispose()


app = FastAPI(
    title="FitCore API",
    version="1.0.0",
    description="API-first health and fitness tracking platform",
    openapi_url="/api/v1/openapi.json",
    docs_url="/docs",
    redoc_url="/redoc",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

register_exception_handlers(app)

app.include_router(v1_router, prefix="/api/v1")


@app.get("/health", tags=["Health"])
async def health():
    return {"status": "ok"}


@app.get("/discord/connect", response_class=HTMLResponse, include_in_schema=False)
async def discord_connect_page(request: Request, token: str = ""):
    return HTMLResponse(f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>FitCore — Link Discord Account</title>
  <style>
    * {{ box-sizing: border-box; margin: 0; padding: 0; }}
    body {{ font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif;
            background: #0f0f0f; color: #e0e0e0; display: flex;
            justify-content: center; align-items: center; min-height: 100vh; }}
    .card {{ background: #1a1a1a; border: 1px solid #2a2a2a; border-radius: 12px;
             padding: 2rem; width: 100%; max-width: 400px; }}
    h1 {{ font-size: 1.4rem; margin-bottom: 0.4rem; color: #fff; }}
    p {{ color: #888; font-size: 0.9rem; margin-bottom: 1.5rem; }}
    label {{ display: block; font-size: 0.85rem; color: #aaa; margin-bottom: 0.3rem; }}
    input {{ width: 100%; padding: 0.65rem 0.9rem; background: #111; border: 1px solid #333;
             border-radius: 8px; color: #fff; font-size: 0.95rem; margin-bottom: 1rem; }}
    input:focus {{ outline: none; border-color: #5865F2; }}
    button {{ width: 100%; padding: 0.75rem; background: #5865F2; color: #fff;
              border: none; border-radius: 8px; font-size: 1rem; cursor: pointer; }}
    button:hover {{ background: #4752c4; }}
    button:disabled {{ background: #333; cursor: not-allowed; }}
    .msg {{ margin-top: 1rem; padding: 0.75rem; border-radius: 8px; font-size: 0.9rem;
            text-align: center; display: none; }}
    .msg.success {{ background: #1a3a1a; color: #57F287; border: 1px solid #57F287; }}
    .msg.error   {{ background: #3a1a1a; color: #ED4245; border: 1px solid #ED4245; }}
  </style>
</head>
<body>
  <div class="card">
    <h1>💪 Link Discord Account</h1>
    <p>Sign in with your FitCore account to connect it to Discord.</p>
    <label for="email">Email</label>
    <input type="email" id="email" placeholder="you@example.com" autocomplete="email">
    <label for="password">Password</label>
    <input type="password" id="password" placeholder="••••••••" autocomplete="current-password">
    <button id="btn" onclick="link()">Link Account</button>
    <div class="msg" id="msg"></div>
  </div>
  <script>
    const TOKEN = "{token}";
    async function link() {{
      const btn = document.getElementById('btn');
      const msg = document.getElementById('msg');
      const email = document.getElementById('email').value.trim();
      const password = document.getElementById('password').value;
      msg.style.display = 'none';
      if (!email || !password) {{ showMsg('Please enter your email and password.', 'error'); return; }}
      btn.disabled = true;
      btn.textContent = 'Linking...';
      try {{
        const loginRes = await fetch('/api/v1/auth/login', {{
          method: 'POST',
          headers: {{'Content-Type': 'application/json'}},
          body: JSON.stringify({{email, password}})
        }});
        const loginData = await loginRes.json();
        if (!loginRes.ok) {{ showMsg(loginData?.error?.message || 'Login failed.', 'error'); return; }}
        const accessToken = loginData.data.access_token;
        const callbackRes = await fetch('/api/v1/discord/link/callback?token=' + encodeURIComponent(TOKEN), {{
          headers: {{'Authorization': 'Bearer ' + accessToken}}
        }});
        const callbackData = await callbackRes.json();
        if (!callbackRes.ok) {{ showMsg(callbackData?.error?.message || 'Linking failed.', 'error'); return; }}
        showMsg('✅ Account linked! You can close this tab and return to Discord.', 'success');
        btn.style.display = 'none';
      }} catch (e) {{
        showMsg('Network error. Make sure the FitCore API is running.', 'error');
      }} finally {{
        btn.disabled = false;
        if (btn.textContent === 'Linking...') btn.textContent = 'Link Account';
      }}
    }}
    function showMsg(text, type) {{
      const msg = document.getElementById('msg');
      msg.textContent = text;
      msg.className = 'msg ' + type;
      msg.style.display = 'block';
    }}
    document.addEventListener('keydown', e => {{ if (e.key === 'Enter') link(); }});
    if (!TOKEN) showMsg('Invalid or missing token. Please run /register again.', 'error');
  </script>
</body>
</html>""")
