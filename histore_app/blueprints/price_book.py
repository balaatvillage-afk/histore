from flask import Blueprint, render_template, request, redirect, url_for, flash
from histore_app.models.database import get_db
from datetime import datetime
bp = Blueprint("price_book", __name__)

@bp.route("/")
def index():
    db=get_db(); s=request.args.get("search","")
    q="SELECT * FROM grocery_items WHERE active=1"; p=[]
    if s: q+=" AND (upc LIKE ? OR description LIKE ?)"; p+=[f"%{s}%",f"%{s}%"]
    q+=" ORDER BY description LIMIT 100"
    items=db.execute(q,p).fetchall(); db.close()
    return render_template("price_book/index.html", now=datetime.now(), items=items, search=s)

@bp.route("/update/<int:id>", methods=["POST"])
def update(id):
    cost=float(request.form.get("cost",0)); retail=float(request.form.get("retail_price",0))
    margin=round(((retail-cost)/retail)*100,2) if retail>0 else 0
    db=get_db()
    db.execute("UPDATE grocery_items SET cost=?,retail_price=?,margin=?,updated_at=datetime('now') WHERE id=?",(cost,retail,margin,id))
    db.commit(); db.close(); flash("Price updated","success"); return redirect(url_for("price_book.index"))
