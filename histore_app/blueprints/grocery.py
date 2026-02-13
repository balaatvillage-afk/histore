from flask import Blueprint, render_template, request, redirect, url_for, flash
from histore_app.models.database import get_db
from datetime import datetime
import csv, io
bp = Blueprint("grocery", __name__)

@bp.route("/")
def index():
    db=get_db(); s=request.args.get("search",""); dept=request.args.get("dept","")
    q="SELECT * FROM grocery_items WHERE active=1"; p=[]
    if s: q+=" AND (upc LIKE ? OR description LIKE ?)"; p+=[f"%{s}%",f"%{s}%"]
    if dept: q+=" AND department=?"; p.append(dept)
    q+=" ORDER BY description"
    items=db.execute(q,p).fetchall()
    depts=db.execute("SELECT DISTINCT department FROM grocery_items WHERE active=1 AND department IS NOT NULL ORDER BY department").fetchall()
    db.close()
    return render_template("grocery/index.html", now=datetime.now(), items=items, departments=depts, search=s, current_dept=dept)

@bp.route("/add", methods=["GET","POST"])
def add():
    if request.method=="POST":
        cost=float(request.form.get("cost",0)); retail=float(request.form.get("retail_price",0))
        margin=round(((retail-cost)/retail)*100,2) if retail>0 else 0
        db=get_db()
        try:
            db.execute("INSERT INTO grocery_items(upc,description,department,cost,retail_price,margin) VALUES(?,?,?,?,?,?)",
                       (request.form.get("upc",""),request.form.get("description",""),request.form.get("department",""),cost,retail,margin))
            db.commit(); flash("Item added","success"); return redirect(url_for("grocery.index"))
        except Exception as e: flash(f"Error: {e}","danger")
        finally: db.close()
    return render_template("grocery/add.html", now=datetime.now())

@bp.route("/edit/<int:id>", methods=["GET","POST"])
def edit(id):
    db=get_db()
    if request.method=="POST":
        cost=float(request.form.get("cost",0)); retail=float(request.form.get("retail_price",0))
        margin=round(((retail-cost)/retail)*100,2) if retail>0 else 0
        db.execute("UPDATE grocery_items SET description=?,department=?,cost=?,retail_price=?,margin=?,updated_at=datetime('now') WHERE id=?",
                   (request.form.get("description",""),request.form.get("department",""),cost,retail,margin,id))
        db.commit(); db.close(); flash("Updated","success"); return redirect(url_for("grocery.index"))
    item=db.execute("SELECT * FROM grocery_items WHERE id=?",(id,)).fetchone(); db.close()
    return render_template("grocery/edit.html", now=datetime.now(), item=item)

@bp.route("/delete/<int:id>", methods=["POST"])
def delete(id):
    db=get_db(); db.execute("UPDATE grocery_items SET active=0 WHERE id=?",(id,)); db.commit(); db.close()
    flash("Item removed","success"); return redirect(url_for("grocery.index"))

@bp.route("/import", methods=["GET","POST"])
def import_items():
    if request.method=="POST":
        f=request.files.get("file")
        if not f: flash("No file","danger"); return redirect(url_for("grocery.import_items"))
        try:
            reader=csv.DictReader(io.StringIO(f.read().decode("utf-8")))
            db=get_db(); count=0
            for row in reader:
                cost=float(row.get("cost",0)); retail=float(row.get("retail_price",0))
                margin=round(((retail-cost)/retail)*100,2) if retail>0 else 0
                db.execute("INSERT OR IGNORE INTO grocery_items(upc,description,department,cost,retail_price,margin) VALUES(?,?,?,?,?,?)",
                           (row.get("upc",""),row.get("description",""),row.get("department",""),cost,retail,margin))
                count+=1
            db.commit(); db.close(); flash(f"Imported {count} items","success"); return redirect(url_for("grocery.index"))
        except Exception as e: flash(f"Error: {e}","danger")
    return render_template("grocery/import.html", now=datetime.now())
