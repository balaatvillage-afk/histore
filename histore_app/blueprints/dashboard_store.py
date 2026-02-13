from flask import Blueprint, render_template, request, redirect, url_for, flash, jsonify
from histore_app.models.database import get_db
from datetime import date, datetime, timedelta
import calendar

bp = Blueprint("dashboard_store", __name__)

@bp.route("/")
def index():
    """Calendar view showing monthly overview"""
    year = int(request.args.get('year', date.today().year))
    month = int(request.args.get('month', date.today().month))
    
    # Get first and last day of the month
    first_day = date(year, month, 1)
    last_day = date(year, month, calendar.monthrange(year, month)[1])
    
    db = get_db()
    
    # Get all reports for this month
    reports = db.execute("""
        SELECT report_date,
               (grocery_tax + grocery_nontax + cigarette + tobacco + beer + wine + soda + candy + chip + novelty) as inside_sales,
               total_gas_volume as gas_volume,
               short_over
        FROM store_daily_reports
        WHERE report_date BETWEEN ? AND ?
    """, (first_day.isoformat(), last_day.isoformat())).fetchall()
    
    # Convert to dict for easy lookup
    reports_dict = {r['report_date']: r for r in reports}
    
    # Calculate monthly totals
    monthly_totals = db.execute("""
        SELECT 
            SUM(grocery_tax + grocery_nontax + cigarette + tobacco + beer + wine + soda + candy + chip + novelty) as total_merchandise,
            SUM(total_gas_volume) as total_gas_volume,
            SUM(short_over) as total_short_over
        FROM store_daily_reports
        WHERE report_date BETWEEN ? AND ?
    """, (first_day.isoformat(), last_day.isoformat())).fetchone()
    
    db.close()
    
    # Generate calendar data
    cal = calendar.monthcalendar(year, month)
    month_name = calendar.month_name[month]
    
    return render_template('dashboard_store/index.html',
                         calendar_data=cal,
                         reports=reports_dict,
                         year=year,
                         month=month,
                         month_name=month_name,
                         monthly_totals=monthly_totals,
                         now=datetime.now())

@bp.route("/report/<report_date>", methods=['GET', 'POST'])
def daily_report(report_date):
    """Daily report form"""
    db = get_db()
    
    if request.method == 'POST':
        # Get all form values
        data = {
            'grocery_tax': float(request.form.get('grocery_tax', 0)),
            'grocery_nontax': float(request.form.get('grocery_nontax', 0)),
            'cigarette': float(request.form.get('cigarette', 0)),
            'tobacco': float(request.form.get('tobacco', 0)),
            'beer': float(request.form.get('beer', 0)),
            'wine': float(request.form.get('wine', 0)),
            'soda': float(request.form.get('soda', 0)),
            'candy': float(request.form.get('candy', 0)),
            'chip': float(request.form.get('chip', 0)),
            'novelty': float(request.form.get('novelty', 0)),
            'sales_tax': float(request.form.get('sales_tax', 0)),
            'regular_volume': float(request.form.get('regular_volume', 0)),
            'plus_volume': float(request.form.get('plus_volume', 0)),
            'super_volume': float(request.form.get('super_volume', 0)),
            'regular_amount': float(request.form.get('regular_amount', 0)),
            'plus_amount': float(request.form.get('plus_amount', 0)),
            'super_amount': float(request.form.get('super_amount', 0)),
            'bank_deposits': float(request.form.get('bank_deposits', 0)),
            'atm_loaded': float(request.form.get('atm_loaded', 0)),
            'cash_purchases': float(request.form.get('cash_purchases', 0)),
            'pending_invoices': float(request.form.get('pending_invoices', 0)),
            'credit_card_jobber': float(request.form.get('credit_card_jobber', 0)),
            'credit_card_bank': float(request.form.get('credit_card_bank', 0)),
            'ebt_foodstamp': float(request.form.get('ebt_foodstamp', 0)),
            'customer_account': float(request.form.get('customer_account', 0)),
            'cash_expenses': float(request.form.get('cash_expenses', 0)),
        }
        
        # Calculate totals
        data['total_gas_volume'] = data['regular_volume'] + data['plus_volume'] + data['super_volume']
        data['total_gas_amount'] = data['regular_amount'] + data['plus_amount'] + data['super_amount']
        
        # Total IN
        data['total_in'] = (data['grocery_tax'] + data['grocery_nontax'] + data['cigarette'] + 
                           data['tobacco'] + data['beer'] + data['wine'] + data['soda'] + 
                           data['candy'] + data['chip'] + data['novelty'] + data['sales_tax'] +
                           data['total_gas_amount'])
        
        # Total OUT
        data['total_out'] = (data['bank_deposits'] + data['atm_loaded'] + data['cash_purchases'] +
                            data['pending_invoices'] + data['credit_card_jobber'] + 
                            data['credit_card_bank'] + data['ebt_foodstamp'] + 
                            data['customer_account'] + data['cash_expenses'])
        
        # Short/Over
        data['short_over'] = data['total_in'] - data['total_out']
        
        # Insert or update
        db.execute("""
            INSERT OR REPLACE INTO store_daily_reports 
            (report_date, grocery_tax, grocery_nontax, cigarette, tobacco, beer, wine, soda, candy, chip, novelty,
             sales_tax, regular_volume, plus_volume, super_volume, total_gas_volume, regular_amount, plus_amount,
             super_amount, total_gas_amount, bank_deposits, atm_loaded, cash_purchases, pending_invoices,
             credit_card_jobber, credit_card_bank, ebt_foodstamp, customer_account, cash_expenses,
             total_in, total_out, short_over, updated_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, datetime('now'))
        """, (report_date, data['grocery_tax'], data['grocery_nontax'], data['cigarette'], data['tobacco'],
              data['beer'], data['wine'], data['soda'], data['candy'], data['chip'], data['novelty'],
              data['sales_tax'], data['regular_volume'], data['plus_volume'], data['super_volume'],
              data['total_gas_volume'], data['regular_amount'], data['plus_amount'], data['super_amount'],
              data['total_gas_amount'], data['bank_deposits'], data['atm_loaded'], data['cash_purchases'],
              data['pending_invoices'], data['credit_card_jobber'], data['credit_card_bank'],
              data['ebt_foodstamp'], data['customer_account'], data['cash_expenses'],
              data['total_in'], data['total_out'], data['short_over']))
        
        db.commit()
        db.close()
        flash('Report saved successfully', 'success')
        return redirect(url_for('dashboard_store.index'))
    
    # GET request - load existing report or show blank form
    report = db.execute("SELECT * FROM store_daily_reports WHERE report_date = ?", (report_date,)).fetchone()
    db.close()
    
    return render_template('dashboard_store/daily_report.html',
                         report_date=report_date,
                         report=report,
                         now=datetime.now())
