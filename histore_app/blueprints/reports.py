from flask import Blueprint, render_template, request, Response
from histore_app.models.database import get_db
from datetime import date, datetime, timedelta
import csv, io
bp = Blueprint("reports", __name__)

@bp.route("/")
def index():
    return render_template("reports/index.html", now=datetime.now())

@bp.route("/sales")
def sales():
    s=request.args.get("start",(date.today()-timedelta(days=7)).isoformat())
    e=request.args.get("end",date.today().isoformat())
    db=get_db()
    rows=db.execute("SELECT * FROM daily_sales WHERE sale_date BETWEEN ? AND ? ORDER BY sale_date DESC",(s,e)).fetchall()
    total=db.execute("SELECT COALESCE(SUM(total_sales),0) as t FROM daily_sales WHERE sale_date BETWEEN ? AND ?",(s,e)).fetchone()["t"]
    db.close()
    return render_template("reports/sales_report.html", now=datetime.now(), sales=rows, total=total, start_date=s, end_date=e)

@bp.route("/tender")
def tender():
    d=request.args.get("date",date.today().isoformat()); db=get_db()
    rows=db.execute("SELECT t.name, COALESCE(SUM(te.amount),0) as total FROM tender_types t LEFT JOIN tender_entries te ON t.id=te.tender_type_id AND te.sale_date=? WHERE t.active=1 GROUP BY t.id,t.name",(d,)).fetchall()
    db.close()
    return render_template("reports/tender_report.html", now=datetime.now(), tenders=rows, report_date=d)

@bp.route("/export/sales")
def export_sales():
    s=request.args.get("start",(date.today()-timedelta(days=30)).isoformat())
    e=request.args.get("end",date.today().isoformat()); db=get_db()
    rows=db.execute("SELECT * FROM daily_sales WHERE sale_date BETWEEN ? AND ? ORDER BY sale_date",(s,e)).fetchall(); db.close()
    out=io.StringIO(); wr=csv.writer(out)
    wr.writerow(["Date","Grocery","Fuel","Lottery","Services","Total","Closed"])
    for r in rows: wr.writerow([r["sale_date"],r["grocery_sales"],r["fuel_sales"],r["lottery_sales"],r["service_sales"],r["total_sales"],"Yes" if r["is_closed"] else "No"])
    out.seek(0)
    return Response(out.getvalue(),mimetype="text/csv",headers={"Content-Disposition":"attachment;filename=sales_report.csv"})
