import os
from flask import Flask, render_template

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

def create_app():
    app = Flask(__name__,
                template_folder=os.path.join(BASE_DIR, "templates"),
                static_folder=os.path.join(BASE_DIR, "static"))
    app.config["SECRET_KEY"] = os.environ.get("SECRET_KEY", "dev-change-me-in-production")

    from histore_app.models.database import init_db, seed_data
    with app.app_context():
        init_db()
        seed_data()

    from histore_app.blueprints.dashboard     import bp as bp_dash
    from histore_app.blueprints.basic_tasks   import bp as bp_bt
    from histore_app.blueprints.day_closing   import bp as bp_dc
    from histore_app.blueprints.grocery       import bp as bp_gr
    from histore_app.blueprints.gas           import bp as bp_ga
    from histore_app.blueprints.lottery       import bp as bp_lo
    from histore_app.blueprints.services      import bp as bp_sv
    from histore_app.blueprints.tender_types  import bp as bp_tt
    from histore_app.blueprints.bank          import bp as bp_bk
    from histore_app.blueprints.other_entries import bp as bp_oe
    from histore_app.blueprints.reports       import bp as bp_rp
    from histore_app.blueprints.scan_data     import bp as bp_sd
    from histore_app.blueprints.price_book    import bp as bp_pb
    from histore_app.blueprints.payroll       import bp as bp_py
    from histore_app.blueprints.settings      import bp as bp_st
    from histore_app.blueprints.dashboard_store import bp as bp_dash_store
    from histore_app.blueprints.dashboard_deli import bp as bp_dash_deli
    from histore_app.blueprints.dashboard_check_cashing import bp as bp_dash_check
    from histore_app.blueprints.dashboard_reports import bp as bp_dash_reports
    from histore_app.blueprints.dashboard_settings import bp as bp_dash_settings
    from histore_app.blueprints.dashboard_quickbooks import bp as bp_dash_qb

    app.register_blueprint(bp_dash)
    app.register_blueprint(bp_bt,  url_prefix="/basic-tasks")
    app.register_blueprint(bp_dc,  url_prefix="/day-closing")
    app.register_blueprint(bp_gr,  url_prefix="/grocery")
    app.register_blueprint(bp_ga,  url_prefix="/gas")
    app.register_blueprint(bp_lo,  url_prefix="/lottery")
    app.register_blueprint(bp_sv,  url_prefix="/services")
    app.register_blueprint(bp_tt,  url_prefix="/tender-types")
    app.register_blueprint(bp_bk,  url_prefix="/bank")
    app.register_blueprint(bp_oe,  url_prefix="/other-entries")
    app.register_blueprint(bp_rp,  url_prefix="/reports")
    app.register_blueprint(bp_sd,  url_prefix="/scan-data")
    app.register_blueprint(bp_pb,  url_prefix="/price-book")
    app.register_blueprint(bp_py,  url_prefix="/payroll")
    app.register_blueprint(bp_st,  url_prefix="/settings")
    app.register_blueprint(bp_dash_store, url_prefix="/dashboard/store")
    app.register_blueprint(bp_dash_deli, url_prefix="/dashboard/deli")
    app.register_blueprint(bp_dash_check, url_prefix="/dashboard/check-cashing")
    app.register_blueprint(bp_dash_reports, url_prefix="/dashboard/reports")
    app.register_blueprint(bp_dash_settings, url_prefix="/dashboard/settings")
    app.register_blueprint(bp_dash_qb, url_prefix="/dashboard/quickbooks")

    @app.template_filter("currency")
    def fmt_currency(v):
        try: return f"${float(v or 0):,.2f}"
        except: return "$0.00"

    @app.template_filter("percentage")
    def fmt_pct(v):
        try: return f"{float(v or 0):.2f}%"
        except: return "0.00%"

    @app.errorhandler(404)
    def err404(e): return render_template("404.html"), 404

    @app.errorhandler(500)
    def err500(e): return render_template("500.html"), 500

    return app
