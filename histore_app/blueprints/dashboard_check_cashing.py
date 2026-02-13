from flask import Blueprint, render_template, request, redirect, url_for, flash
from histore_app.models.database import get_db
from datetime import date, datetime
import calendar

bp = Blueprint("dashboard_check_cashing", __name__)

@bp.route("/")
def index():
    """Check cashing calendar view"""
    year = int(request.args.get('year', date.today().year))
    month = int(request.args.get('month', date.today().month))
    
    first_day = date(year, month, 1)
    last_day = date(year, month, calendar.monthrange(year, month)[1])
    
    db = get_db()
    reports = db.execute("""
        SELECT report_date, checks_cashed, fees_collected, total_transactions
        FROM check_cashing_reports
        WHERE report_date BETWEEN ? AND ?
    """, (first_day.isoformat(), last_day.isoformat())).fetchall()
    
    reports_dict = {r['report_date']: r for r in reports}
    
    monthly_totals = db.execute("""
        SELECT SUM(checks_cashed) as total_checks, SUM(fees_collected) as total_fees,
               SUM(total_transactions) as total_count
        FROM check_cashing_reports
        WHERE report_date BETWEEN ? AND ?
    """, (first_day.isoformat(), last_day.isoformat())).fetchone()
    
    db.close()
    
    cal = calendar.monthcalendar(year, month)
    month_name = calendar.month_name[month]
    
    return render_template('dashboard_check_cashing/index.html',
                         calendar_data=cal, reports=reports_dict,
                         year=year, month=month, month_name=month_name,
                         monthly_totals=monthly_totals, now=datetime.now())

@bp.route("/report/<report_date>", methods=['GET', 'POST'])
def daily_report(report_date):
    """Check cashing daily report"""
    db = get_db()
    
    if request.method == 'POST':
        checks_cashed = float(request.form.get('checks_cashed', 0))
        fees_collected = float(request.form.get('fees_collected', 0))
        total_transactions = int(request.form.get('total_transactions', 0))
        
        db.execute("""
            INSERT OR REPLACE INTO check_cashing_reports
            (report_date, checks_cashed, fees_collected, total_transactions, updated_at)
            VALUES (?, ?, ?, ?, datetime('now'))
        """, (report_date, checks_cashed, fees_collected, total_transactions))
        
        db.commit()
        db.close()
        flash('Check cashing report saved', 'success')
        return redirect(url_for('dashboard_check_cashing.index'))
    
    report = db.execute("SELECT * FROM check_cashing_reports WHERE report_date = ?", (report_date,)).fetchone()
    db.close()
    
    return render_template('dashboard_check_cashing/daily_report.html',
                         report_date=report_date, report=report, now=datetime.now())
