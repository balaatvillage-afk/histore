from flask import Blueprint, render_template, request, flash, redirect, url_for
from histore_app.models.database import get_db
from datetime import datetime, date

bp = Blueprint("dashboard_quickbooks", __name__)

@bp.route("/")
def index():
    """QuickBooks integration page"""
    db = get_db()
    
    # Get recent exports
    recent_exports = db.execute("""
        SELECT report_date, total_in, total_out FROM store_daily_reports
        ORDER BY report_date DESC LIMIT 10
    """).fetchall()
    
    db.close()
    
    return render_template('dashboard_quickbooks/index.html',
                         recent_exports=recent_exports, now=datetime.now())

@bp.route("/export/<report_date>")
def export_to_quickbooks(report_date):
    """Export data to QuickBooks format"""
    db = get_db()
    report = db.execute("SELECT * FROM store_daily_reports WHERE report_date = ?", (report_date,)).fetchone()
    db.close()
    
    if report:
        flash(f'QuickBooks export prepared for {report_date} (Integration feature coming soon)', 'info')
    else:
        flash('No data found for this date', 'danger')
    
    return redirect(url_for('dashboard_quickbooks.index'))
