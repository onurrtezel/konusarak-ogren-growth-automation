# -*- coding: utf-8 -*-
"""
Konuşarak Öğren - Flask API Backend
Serves the frontend and provides REST API endpoints for lead management.
"""

import json
import os
import subprocess
import sys
from flask import Flask, jsonify, request, send_from_directory, abort
from flask_cors import CORS

# ──────────────────────────────────────────────
# APP SETUP
# ──────────────────────────────────────────────

app = Flask(__name__, static_folder=None)
CORS(app)

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_ROOT = os.path.dirname(SCRIPT_DIR)
DATA_DIR = os.path.join(PROJECT_ROOT, "data")
LEADS_FILE = os.path.join(DATA_DIR, "leads_final.json")


def load_leads():
    """Load leads from the JSON file."""
    if not os.path.exists(LEADS_FILE):
        return []
    with open(LEADS_FILE, "r", encoding="utf-8") as f:
        return json.load(f)


def save_leads(leads):
    """Save leads to the JSON file."""
    with open(LEADS_FILE, "w", encoding="utf-8") as f:
        json.dump(leads, f, ensure_ascii=False, indent=2)

    # Also update data.js for the static frontend
    data_js_path = os.path.join(PROJECT_ROOT, "data.js")
    with open(data_js_path, "w", encoding="utf-8") as f:
        f.write("/* ====================================\n")
        f.write("   KONUŞARAK ÖĞREN — LEADS DATA STORE\n")
        f.write("   Updated via Flask API\n")
        f.write("   ==================================== */\n\n")
        f.write("const LEADS_DATA = ")
        json.dump(leads, f, ensure_ascii=False, indent=2)
        f.write(";\n")


# ──────────────────────────────────────────────
# STATIC FILE SERVING
# ──────────────────────────────────────────────

@app.route("/")
def serve_index():
    """Serve the main index.html."""
    return send_from_directory(PROJECT_ROOT, "index.html")


@app.route("/<path:filename>")
def serve_static(filename):
    """Serve static files from the project root."""
    # Only serve known static files for security
    allowed_extensions = {".html", ".css", ".js", ".json", ".png", ".jpg", ".svg", ".ico", ".woff", ".woff2", ".ttf"}
    ext = os.path.splitext(filename)[1]
    if ext not in allowed_extensions:
        abort(403)
    return send_from_directory(PROJECT_ROOT, filename)


# ──────────────────────────────────────────────
# API ENDPOINTS
# ──────────────────────────────────────────────

@app.route("/api/leads", methods=["GET"])
def get_leads():
    """Get all leads with filtering, searching, and sorting."""
    leads = load_leads()

    search = request.args.get("search", "").lower().strip()
    sector = request.args.get("sector", "")
    stage = request.args.get("stage", "")
    min_score = request.args.get("min_score", type=int)
    sort_by = request.args.get("sort_by", "lead_score")
    sort_order = request.args.get("sort_order", "desc")

    # Apply filters
    filtered_leads = []
    for lead in leads:
        if search:
            haystack = f"{lead.get('full_name')} {lead.get('company')} {lead.get('title')} {lead.get('email')} {lead.get('company_sector')}".lower()
            if search not in haystack:
                continue
        if sector and lead.get("company_sector") != sector:
            continue
        if stage and lead.get("pipeline_stage") != stage:
            continue
        if min_score is not None and lead.get("lead_score", 0) < min_score:
            continue
        filtered_leads.append(lead)

    # Apply sorting
    reverse = sort_order == "desc"
    
    def get_sort_key(item):
        val = item.get(sort_by)
        if isinstance(val, str):
            return val.lower()
        if val is None:
            return 0 if isinstance(sort_by, (int, float)) else ""
        return val

    filtered_leads.sort(key=get_sort_key, reverse=reverse)

    return jsonify(filtered_leads)


@app.route("/api/leads/<int:lead_id>", methods=["GET"])
def get_lead(lead_id):
    """Get details for a single lead."""
    leads = load_leads()
    for lead in leads:
        if lead.get("id") == lead_id:
            return jsonify(lead)
    abort(404, description="Lead not found")


@app.route("/api/leads/<int:lead_id>/stage", methods=["PUT"])
def update_lead_stage(lead_id):
    """Update the pipeline stage for a lead."""
    data = request.get_json() or {}
    new_stage = data.get("stage")

    valid_stages = {"new", "contacted", "replied", "meeting", "won"}
    if new_stage not in valid_stages:
        return jsonify({"error": f"Invalid stage. Must be one of {list(valid_stages)}"}), 400

    leads = load_leads()
    updated = False
    for lead in leads:
        if lead.get("id") == lead_id:
            lead["pipeline_stage"] = new_stage
            updated = True
            break

    if not updated:
        abort(404, description="Lead not found")

    save_leads(leads)
    return jsonify({"success": True, "lead_id": lead_id, "new_stage": new_stage})


@app.route("/api/analytics", methods=["GET"])
def get_analytics():
    """Get aggregated analytics stats."""
    leads = load_leads()
    if not leads:
        return jsonify({
            "total_leads": 0,
            "avg_score": 0,
            "sectors": {},
            "stages": {},
            "score_histogram": [0, 0, 0, 0, 0]
        })

    total_leads = len(leads)
    avg_score = sum(l.get("lead_score", 0) for l in leads) / total_leads

    # Sectors distribution
    sectors = {}
    # Stages distribution
    stages = {}
    # Score histogram
    histogram = [0, 0, 0, 0, 0]  # [0-19, 20-39, 40-59, 60-79, 80-100]

    for lead in leads:
        sec = lead.get("company_sector", "Diğer")
        sectors[sec] = sectors.get(sec, 0) + 1

        st = lead.get("pipeline_stage", "new")
        stages[st] = stages.get(st, 0) + 1

        score = lead.get("lead_score", 0)
        if score < 20:
            histogram[0] += 1
        elif score < 40:
            histogram[1] += 1
        elif score < 60:
            histogram[2] += 1
        elif score < 80:
            histogram[3] += 1
        else:
            histogram[4] += 1

    return jsonify({
        "total_leads": total_leads,
        "avg_score": round(avg_score, 1),
        "sectors": sectors,
        "stages": stages,
        "score_histogram": histogram
    })


@app.route("/api/workflow", methods=["GET", "POST"])
def get_workflow_status():
    """GET returns execution status, POST triggers a pipeline rerun."""
    log_file = os.path.join(DATA_DIR, "pipeline_run.log")
    
    if request.method == "POST":
        # Rerun pipeline asynchronously or synchronously
        try:
            print("🔄 REST API Triggered Pipeline Run")
            run_script = os.path.join(SCRIPT_DIR, "run_pipeline.py")
            
            # Run pipeline and save output to log file
            with open(log_file, "w", encoding="utf-8") as out:
                subprocess.run([sys.executable, run_script], stdout=out, stderr=out)
                
            return jsonify({"success": True, "message": "Pipeline completed successfully"})
        except Exception as e:
            return jsonify({"success": False, "error": str(e)}), 500

    # GET method: return logs
    logs = ""
    if os.path.exists(log_file):
        with open(log_file, "r", encoding="utf-8") as f:
            logs = f.read()
    else:
        logs = "No pipeline run logs available yet. Trigger the pipeline to generate logs."

    # Determine status based on leads file existence
    status = "idle"
    if os.path.exists(LEADS_FILE):
        status = "completed"
        
    return jsonify({
        "status": status,
        "logs": logs,
        "last_run": os.path.getmtime(LEADS_FILE) if os.path.exists(LEADS_FILE) else None
    })


if __name__ == "__main__":
    # Serve on port 5001 to avoid conflicts
    app.run(host="127.0.0.1", port=5001, debug=True)
