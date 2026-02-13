from flask import Blueprint, render_template, request, Response
from histore_app.models.database import get_db
from datetime import date, datetime, timedelta
import csv, io

bp = Blueprint("dashboard_reports", __name__)

@bp.route("/")
def index():
    """Dashboard reports overview"""
    default_start = (date.today() - timedelta(days=30)).strftime('%Y-%m-%d')
    default_end = date.today().strftime('%Y-%m-%d')
    return render_template('dashboard_reports/index.html', now=datetime.now(), 
                         default_start=default_start, default_end=default_end)

@bp.route("/combined")
def combined():
    """Combined report across all dashboard modules"""
    start = request.args.get('start', (date.today()-timedelta(days=30)).isoformat())
    end = request.args.get('end', date.today().isoformat())
    
    db = get_db()
    
    store = db.execute("""
        SELECT report_date, total_in, total_out, short_over
        FROM store_daily_reports
        WHERE report_date BETWEEN ? AND ?
        ORDER BY report_date DESC
    """, (start, end)).fetchall()
    
    deli = db.execute("""
        SELECT report_date, total_in, total_out, short_over
        FROM deli_daily_reports
        WHERE report_date BETWEEN ? AND ?
        ORDER BY report_date DESC
    """, (start, end)).fetchall()
    
    checks = db.execute("""
        SELECT report_date, checks_cashed, fees_collected
        FROM check_cashing_reports
        WHERE report_date BETWEEN ? AND ?
        ORDER BY report_date DESC
    """, (start, end)).fetchall()
    
    db.close()
    
    return render_template('dashboard_reports/combined.html',
                         store=store, deli=deli, checks=checks,
                         start_date=start, end_date=end, now=datetime.now())
