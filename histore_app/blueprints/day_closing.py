from flask import Blueprint, render_template, request, redirect, url_for, flash
from histore_app.models.database import get_db
from datetime import date, datetime
bp = Blueprint("day_closing", __name__)

@bp.route("/")
def index():
    db = get_db(); today = date.today().isoformat()
    sales   = db.execute("SELECT * FROM daily_sales WHERE sale_date=?",(today,)).fetchone()
    tenders = db.execute("SELECT t.name, COALESCE(SUM(te.amount),0) as total FROM tender_types t LEFT JOIN tender_entries te ON t.id=te.tender_type_id AND te.sale_date=? WHERE t.active=1 GROUP BY t.id,t.name",(today,)).fetchall()
    closing = db.execute("SELECT * FROM day_closing WHERE closing_date=?",(today,)).fetchone()
    db.close()
    system_cash = next((t["total"] for t in tenders if t["name"]=="Cash"), 0)
    return render_template("day_closing/index.html", now=datetime.now(), today=today,
        sales=sales, tender_totals=tenders, system_cash=system_cash, closing=closing)

@bp.route("/close", methods=["POST"])
def close():
    today = date.today().isoformat()
    actual=float(request.form.get("actual_cash",0)); system=float(request.form.get("system_cash",0))
    total=float(request.form.get("total_sales",0))
    db=get_db()
    db.execute("INSERT OR REPLACE INTO day_closing(closing_date,system_cash,actual_cash,over_short,total_sales,notes,closed_by) VALUES(?,?,?,?,?,?,?)",
               (today,system,actual,actual-system,total,request.form.get("notes",""),request.form.get("closed_by","")))
    db.execute("UPDATE daily_sales SET is_closed=1,closed_at=? WHERE sale_date=?",(datetime.now().isoformat(),today))
    db.commit(); db.close(); flash("Day closed successfully","success")
    return redirect(url_for("day_closing.index"))

@bp.route("/reopen", methods=["POST"])
def reopen():
    today=date.today().isoformat(); db=get_db()
    db.execute("UPDATE daily_sales SET is_closed=0,closed_at=NULL WHERE sale_date=?",(today,))
    db.execute("DELETE FROM day_closing WHERE closing_date=?",(today,))
    db.commit(); db.close(); flash("Day reopened","warning")
    return redirect(url_for("day_closing.index"))
