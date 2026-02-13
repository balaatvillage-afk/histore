from flask import Blueprint, render_template
from histore_app.models.database import get_db
from datetime import date, datetime, timedelta
bp = Blueprint("dashboard", __name__)

@bp.route("/")
def index():
    db = get_db(); today = date.today().isoformat()
    db.execute("INSERT OR IGNORE INTO daily_sales(sale_date) VALUES(?)",(today,)); db.commit()
    row = db.execute("SELECT * FROM daily_sales WHERE sale_date=?",(today,)).fetchone()
    cash = db.execute("SELECT SUM(CASE WHEN transaction_type='cash_in' THEN amount ELSE -amount END) as n FROM cash_transactions WHERE transaction_date=?",(today,)).fetchone()
    notes = db.execute("SELECT * FROM shift_notes WHERE note_date>=? ORDER BY created_at DESC LIMIT 5",((date.today()-timedelta(days=7)).isoformat(),)).fetchall()
    low = db.execute("SELECT COUNT(*) FROM grocery_items WHERE retail_price<5 AND active=1").fetchone()[0]
    total_items = db.execute("SELECT COUNT(*) FROM grocery_items WHERE active=1").fetchone()[0]
    db.close()
    return render_template("dashboard/index.html", now=datetime.now(), today=today,
        grocery_sales=row["grocery_sales"] or 0, fuel_sales=row["fuel_sales"] or 0,
        lottery_sales=row["lottery_sales"] or 0, total_sales=row["total_sales"] or 0,
        net_cash=cash["n"] or 0, low_stock=low, total_items=total_items,
        is_closed=row["is_closed"] or 0, recent_notes=notes)
