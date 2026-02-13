from flask import Blueprint, render_template, request, redirect, url_for, flash
from histore_app.models.database import get_db
from datetime import datetime

bp = Blueprint("dashboard_settings", __name__)

@bp.route("/", methods=['GET', 'POST'])
def index():
    """Dashboard settings"""
    db = get_db()
    
    if request.method == 'POST':
        # Save settings
        settings = {
            'store_enabled': request.form.get('store_enabled', 'off'),
            'deli_enabled': request.form.get('deli_enabled', 'off'),
            'check_cashing_enabled': request.form.get('check_cashing_enabled', 'off'),
            'quickbooks_enabled': request.form.get('quickbooks_enabled', 'off'),
        }
        
        for key, value in settings.items():
            db.execute("""
                INSERT OR REPLACE INTO dashboard_settings (setting_key, setting_value, updated_at)
                VALUES (?, ?, datetime('now'))
            """, (key, value))
        
        db.commit()
        db.close()
        flash('Settings saved', 'success')
        return redirect(url_for('dashboard_settings.index'))
    
    # Load settings
    settings_rows = db.execute("SELECT setting_key, setting_value FROM dashboard_settings").fetchall()
    settings = {row['setting_key']: row['setting_value'] for row in settings_rows}
    db.close()
    
    return render_template('dashboard_settings/index.html', settings=settings, now=datetime.now())
