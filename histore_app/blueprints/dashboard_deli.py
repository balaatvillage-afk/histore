from flask import Blueprint, render_template, request, redirect, url_for, flash
from histore_app.models.database import get_db
from datetime import date, datetime
import calendar

bp = Blueprint("dashboard_deli", __name__)

@bp.route("/")
def index():
    """Deli calendar view"""
    year = int(request.args.get('year', date.today().year))
    month = int(request.args.get('month', date.today().month))
    
    first_day = date(year, month, 1)
    last_day = date(year, month, calendar.monthrange(year, month)[1])
    
    db = get_db()
    reports = db.execute("""
        SELECT report_date, (food_sales + beverage_sales + other_sales) as total_sales, short_over
        FROM deli_daily_reports
        WHERE report_date BETWEEN ? AND ?
    """, (first_day.isoformat(), last_day.isoformat())).fetchall()
    
    reports_dict = {r['report_date']: r for r in reports}
    
    monthly_totals = db.execute("""
        SELECT SUM(food_sales + beverage_sales + other_sales) as total_sales,
               SUM(short_over) as total_short_over
        FROM deli_daily_reports
        WHERE report_date BETWEEN ? AND ?
    """, (first_day.isoformat(), last_day.isoformat())).fetchone()
    
    db.close()
    
    cal = calendar.monthcalendar(year, month)
    month_name = calendar.month_name[month]
    
    return render_template('dashboard_deli/index.html',
                         calendar_data=cal, reports=reports_dict,
                         year=year, month=month, month_name=month_name,
                         monthly_totals=monthly_totals, now=datetime.now())

@bp.route("/report/<report_date>", methods=['GET', 'POST'])
def daily_report(report_date):
    """Deli daily report"""
    db = get_db()
    
    if request.method == 'POST':
        food_sales = float(request.form.get('food_sales', 0))
        beverage_sales = float(request.form.get('beverage_sales', 0))
        other_sales = float(request.form.get('other_sales', 0))
        sales_tax = float(request.form.get('sales_tax', 0))
        cash_received = float(request.form.get('cash_received', 0))
        card_received = float(request.form.get('card_received', 0))
        expenses = float(request.form.get('expenses', 0))
        
        total_in = food_sales + beverage_sales + other_sales + sales_tax
        total_out = cash_received + card_received + expenses
        short_over = total_in - total_out
        
        db.execute("""
            INSERT OR REPLACE INTO deli_daily_reports
            (report_date, food_sales, beverage_sales, other_sales, sales_tax,
             cash_received, card_received, expenses, total_in, total_out, short_over, updated_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, datetime('now'))
        """, (report_date, food_sales, beverage_sales, other_sales, sales_tax,
              cash_received, card_received, expenses, total_in, total_out, short_over))
        
        db.commit()
        db.close()
        flash('Deli report saved', 'success')
        return redirect(url_for('dashboard_deli.index'))
    
    report = db.execute("SELECT * FROM deli_daily_reports WHERE report_date = ?", (report_date,)).fetchone()
    db.close()
    
    return render_template('dashboard_deli/daily_report.html',
                         report_date=report_date, report=report, now=datetime.now())
