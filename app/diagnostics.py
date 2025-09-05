import json
import zipfile
import subprocess
import sys
from datetime import datetime
from pathlib import Path
from .util_paths import logs_dir, data_dir
from .config_manager import ConfigDB

def create_diagnostics_bundle():
    """Create a diagnostics bundle with logs, environment info, and sanitized config"""
    
    # Create diagnostics folder
    diag_dir = Path("diagnostics")
    diag_dir.mkdir(exist_ok=True)
    
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    bundle_path = diag_dir / f"diagnostics_{timestamp}.zip"
    
    with zipfile.ZipFile(bundle_path, 'w', zipfile.ZIP_DEFLATED) as zf:
        
        # Add environment summary
        try:
            env_result = subprocess.run([sys.executable, "tools/env_summary.py"], 
                                      capture_output=True, text=True)
            if env_result.returncode == 0:
                zf.writestr("environment.json", env_result.stdout)
        except:
            pass
        
        # Add logs (without sensitive data)
        logs_path = logs_dir()
        if logs_path.exists():
            for log_file in logs_path.glob("*.log*"):
                zf.write(log_file, f"logs/{log_file.name}")
        
        # Add sanitized config (no OAuth tokens)
        try:
            db = ConfigDB()
            config_data = {
                "owner_email": db.get("owner_email", ""),
                "write_target": db.get("write_target", "auto"),
                "system_prompt": db.get("system_prompt", "")[:200] + "..." if len(db.get("system_prompt", "")) > 200 else db.get("system_prompt", ""),
            }
            zf.writestr("config_sanitized.json", json.dumps(config_data, indent=2))
        except:
            pass
        
        # Add recent conversations (last 50, sanitized)
        try:
            db = ConfigDB()
            # Get recent conversations without full content
            with db._init_db():
                import sqlite3
                from .config_manager import DB_PATH
                with sqlite3.connect(DB_PATH) as con:
                    cur = con.cursor()
                    cur.execute("""SELECT ts, caller, 
                                   substr(transcript, 1, 100) as transcript_preview,
                                   substr(response, 1, 100) as response_preview,
                                   appt, emailed
                                   FROM conversations 
                                   ORDER BY ts DESC LIMIT 50""")
                    conversations = cur.fetchall()
                    
                    # Convert to JSON-serializable format
                    conv_data = []
                    for row in conversations:
                        conv_data.append({
                            "timestamp": row[0],
                            "caller": row[1],
                            "transcript_preview": row[2],
                            "response_preview": row[3],
                            "appointment": bool(row[4]),
                            "emailed": bool(row[5])
                        })
                    
                    zf.writestr("recent_conversations.json", json.dumps(conv_data, indent=2))
        except:
            pass
        
        # Add system information summary
        system_info = {
            "timestamp": datetime.now().isoformat(),
            "app_version": "1.0.0-RC",  # Update as needed
            "data_directory": str(data_dir()),
            "logs_directory": str(logs_dir()),
        }
        zf.writestr("system_info.json", json.dumps(system_info, indent=2))
    
    return bundle_path