from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import subprocess
import os
import sys
from pathlib import Path

app = FastAPI(title="TradingAgents API")

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

TRADINGAGENTS_PATH = Path(__file__).parent / "TradingAgents"

class CommandRequest(BaseModel):
    command: str
    timeout: int = 60

class AnalysisRequest(BaseModel):
    ticker: str
    date: str

def run_command(cmd: str, timeout: int = 60) -> dict:
    """Run command in TradingAgents venv"""
    try:
        bash_cmd = f"cd {TRADINGAGENTS_PATH} && source venv/bin/activate && export $(cat .env | grep -v '^#' | xargs) && {cmd}"
        
        result = subprocess.run(
            ["bash", "-c", bash_cmd],
            capture_output=True,
            text=True,
            timeout=timeout,
            cwd=str(TRADINGAGENTS_PATH)
        )
        
        return {
            "success": result.returncode == 0,
            "output": result.stdout,
            "error": result.stderr
        }
    except subprocess.TimeoutExpired:
        return {
            "success": False,
            "output": "",
            "error": f"Command timed out after {timeout} seconds"
        }
    except Exception as e:
        return {
            "success": False,
            "output": "",
            "error": str(e)
        }

@app.get("/")
def root():
    return {"status": "ok", "service": "TradingAgents API"}

@app.get("/health")
def health():
    return {"status": "healthy"}

@app.post("/api/quick-test")
def quick_test():
    """Run quick test"""
    return run_command("python test_quick.py", timeout=60)

@app.post("/api/verification")
def verification():
    """Run full verification"""
    return run_command("python verify_installation.py", timeout=60)

@app.post("/api/analysis")
def analysis(req: AnalysisRequest):
    """Run simple demo analysis"""
    script = f"""
from tradingagents.graph.trading_graph import TradingAgentsGraph
from tradingagents.default_config import DEFAULT_CONFIG
from dotenv import load_dotenv

load_dotenv()

config = DEFAULT_CONFIG.copy()
config["deep_think_llm"] = "gpt-4o-mini"
config["quick_think_llm"] = "gpt-4o-mini"
config["max_debate_rounds"] = 1
config["max_risk_discuss_rounds"] = 1
config["data_vendors"] = {{
    "core_stock_apis": "yfinance",
    "technical_indicators": "yfinance",
    "fundamental_data": "yfinance",
    "news_data": "yfinance",
}}

try:
    ta = TradingAgentsGraph(debug=True, config=config)
    _, decision = ta.propagate("{req.ticker}", "{req.date}")
    print("\\n=== DECISION ===")
    print(decision)
except Exception as e:
    print(f"Error: {{e}}", file=sys.stderr)
    sys.exit(1)
"""
    
    # Write temp script
    temp_script = TRADINGAGENTS_PATH / "temp_analysis.py"
    temp_script.write_text(script)
    
    try:
        result = run_command("python temp_analysis.py", timeout=300)
        return result
    finally:
        if temp_script.exists():
            temp_script.unlink()

@app.post("/api/command")
def execute_command(req: CommandRequest):
    """Execute whitelisted command"""
    allowed_prefixes = ["python ", "ls", "pwd", "cat ", "pip ", "which ", "echo ", "env"]
    
    if not any(req.command.startswith(p) or req.command == p.strip() for p in allowed_prefixes):
        raise HTTPException(400, f"Command not allowed. Allowed: {allowed_prefixes}")
    
    return run_command(req.command, timeout=req.timeout)

@app.post("/api/diagnose")
def diagnose():
    """Run diagnostics"""
    script = """
import os
import sys
from pathlib import Path

print("=== DIAGNOSTIC REPORT ===\\n")
print(f"Python: {sys.version}")
print(f"Python Path: {sys.executable}\\n")
print(f"Working Directory: {os.getcwd()}\\n")

env_file = Path(".env")
print(f".env exists: {env_file.exists()}")
if env_file.exists():
    print(f".env size: {env_file.stat().st_size} bytes\\n")

print("Environment Variables:")
openai_key = os.getenv('OPENAI_API_KEY')
alpha_key = os.getenv('ALPHA_VANTAGE_API_KEY')
print(f"  OPENAI_API_KEY: {'SET (' + openai_key[-4:] + ')' if openai_key else 'NOT SET'}")
print(f"  ALPHA_VANTAGE_API_KEY: {'SET (' + alpha_key[-4:] + ')' if alpha_key else 'NOT SET'}\\n")

try:
    from dotenv import load_dotenv
    load_dotenv()
    print("✓ dotenv loaded successfully\\n")
    
    openai_key = os.getenv('OPENAI_API_KEY')
    alpha_key = os.getenv('ALPHA_VANTAGE_API_KEY')
    print("After load_dotenv():")
    print(f"  OPENAI_API_KEY: {'SET (' + openai_key[-4:] + ')' if openai_key else 'NOT SET'}")
    print(f"  ALPHA_VANTAGE_API_KEY: {'SET (' + alpha_key[-4:] + ')' if alpha_key else 'NOT SET'}\\n")
except Exception as e:
    print(f"✗ Failed to load dotenv: {e}\\n")

try:
    from tradingagents.graph.trading_graph import TradingAgentsGraph
    from tradingagents.default_config import DEFAULT_CONFIG
    print("✓ TradingAgents imports successful\\n")
    
    try:
        ta = TradingAgentsGraph(debug=False, config=DEFAULT_CONFIG)
        print("✓ TradingAgentsGraph initialized successfully\\n")
    except Exception as e:
        print(f"✗ TradingAgentsGraph initialization failed: {e}\\n")
except Exception as e:
    print(f"✗ TradingAgents import failed: {e}\\n")

print("=== END DIAGNOSTIC ===")
"""
    
    temp_script = TRADINGAGENTS_PATH / "temp_diagnostic.py"
    temp_script.write_text(script)
    
    try:
        result = run_command("python temp_diagnostic.py", timeout=30)
        return result
    finally:
        if temp_script.exists():
            temp_script.unlink()

@app.get("/api/config")
def get_config():
    """Get current configuration"""
    env_file = TRADINGAGENTS_PATH / ".env"
    if not env_file.exists():
        return {"success": True, "config": {}}
    
    config = {}
    for line in env_file.read_text().split('\n'):
        line = line.strip()
        if line and not line.startswith('#'):
            parts = line.split('=', 1)
            if len(parts) == 2:
                config[parts[0].strip()] = parts[1].strip()
    
    return {"success": True, "config": config}

@app.post("/api/config")
def update_config(config: dict):
    """Update configuration"""
    env_file = TRADINGAGENTS_PATH / ".env"
    
    lines = []
    if env_file.exists():
        lines = env_file.read_text().split('\n')
    
    updated_lines = []
    processed_keys = set()
    
    for line in lines:
        stripped = line.strip()
        if stripped.startswith('#') or not stripped:
            updated_lines.append(line)
        else:
            key = stripped.split('=')[0].strip()
            if key in config:
                updated_lines.append(f"{key}={config[key]}")
                processed_keys.add(key)
            else:
                updated_lines.append(line)
    
    for key, value in config.items():
        if key not in processed_keys:
            updated_lines.append(f"{key}={value}")
    
    env_file.write_text('\n'.join(updated_lines))
    
    return {"success": True, "message": "Configuration updated"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)

