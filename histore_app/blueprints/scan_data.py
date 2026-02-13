from flask import Blueprint, render_template, request, redirect, url_for, flash
from histore_app.models.database import get_db
from datetime import date, datetime
import csv, io
bp = Blueprint("scan_data", __name__)

@bp.route("/")
def index():
    db=get_db()
    uploads=db.execute("SELECT upload_date,COUNT(*) as item_count,SUM(total_sales) as total FROM scan_data GROUP BY upload_date ORDER BY upload_date DESC LIMIT 10").fetchall()
    non_sc=db.execute("SELECT * FROM non_scanned_items ORDER BY item_date DESC LIMIT 20").fetchall()
    db.close()
    return render_template("scan_data/index.html", now=datetime.now(), uploads=uploads, non_scanned=non_sc)

@bp.route("/upload", methods=["POST"])
def upload():
    f=request.files.get("file")
    if not f: flash("No file","danger"); return redirect(url_for("scan_data.index"))
    try:
        reader=csv.DictReader(io.StringIO(f.read().decode("utf-8")))
        db=get_db(); today=date.today().isoformat(); count=0
        for row in reader:
            db.execute("INSERT INTO scan_data(upload_date,upc,quantity,total_sales) VALUES(?,?,?,?)",
                       (today,row.get("upc",""),int(row.get("quantity",0)),float(row.get("total_sales",0))))
            count+=1
        db.commit(); db.close(); flash(f"Uploaded {count} records","success")
    except Exception as e: flash(f"Error: {e}","danger")
    return redirect(url_for("scan_data.index"))

@bp.route("/non-scanned", methods=["POST"])
def non_scanned():
    db=get_db()
    db.execute("INSERT INTO non_scanned_items(item_date,upc,description) VALUES(?,?,?)",
               (date.today().isoformat(),request.form.get("upc",""),request.form.get("description","")))
    db.commit(); db.close(); flash("Marked","success"); return redirect(url_for("scan_data.index"))
