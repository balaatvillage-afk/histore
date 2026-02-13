import os, sqlite3
from datetime import date

def _db_path():
    """Always writable: /tmp on Render, project root locally."""
    if os.environ.get("RENDER"):
        return "/tmp/histore.db"
    return os.path.join(os.path.dirname(__file__), "..", "..", "histore.db")

def get_db():
    conn = sqlite3.connect(_db_path())
    conn.row_factory = sqlite3.Row
    return conn

SCHEMA = """
CREATE TABLE IF NOT EXISTS store_settings(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    store_name TEXT NOT NULL, address TEXT, city TEXT, state TEXT,
    zip_code TEXT, phone TEXT, tax_rate REAL DEFAULT 0,
    business_start TEXT DEFAULT "06:00", business_end TEXT DEFAULT "23:00",
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP);

CREATE TABLE IF NOT EXISTS employees(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL, role TEXT, hourly_rate REAL DEFAULT 0,
    active INTEGER DEFAULT 1,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP);

CREATE TABLE IF NOT EXISTS payroll_hours(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    employee_id INTEGER, work_date DATE NOT NULL,
    hours_worked REAL DEFAULT 0, notes TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP);

CREATE TABLE IF NOT EXISTS grocery_items(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    upc TEXT UNIQUE, description TEXT NOT NULL,
    department TEXT, cost REAL DEFAULT 0,
    retail_price REAL DEFAULT 0, margin REAL DEFAULT 0,
    active INTEGER DEFAULT 1,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP);

CREATE TABLE IF NOT EXISTS fuel_types(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL UNIQUE,
    current_price REAL DEFAULT 0, active INTEGER DEFAULT 1);

CREATE TABLE IF NOT EXISTS fuel_sales(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    fuel_type_id INTEGER, sale_date DATE NOT NULL,
    gallons_sold REAL DEFAULT 0, price_per_gallon REAL DEFAULT 0,
    total_amount REAL DEFAULT 0,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY(fuel_type_id) REFERENCES fuel_types(id));

CREATE TABLE IF NOT EXISTS lottery_books(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    book_number TEXT NOT NULL, game_name TEXT,
    ticket_price REAL DEFAULT 0, opening_balance REAL DEFAULT 0,
    closing_balance REAL DEFAULT 0, sales REAL DEFAULT 0,
    status TEXT DEFAULT "open", opened_date DATE, closed_date DATE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP);

CREATE TABLE IF NOT EXISTS online_lottery(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    sale_date DATE NOT NULL UNIQUE,
    sales_amount REAL DEFAULT 0, payouts REAL DEFAULT 0, net REAL DEFAULT 0,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP);

CREATE TABLE IF NOT EXISTS tender_types(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL UNIQUE, active INTEGER DEFAULT 1,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP);

CREATE TABLE IF NOT EXISTS daily_sales(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    sale_date DATE NOT NULL UNIQUE,
    grocery_sales REAL DEFAULT 0, fuel_sales REAL DEFAULT 0,
    lottery_sales REAL DEFAULT 0, service_sales REAL DEFAULT 0,
    total_sales REAL DEFAULT 0, is_closed INTEGER DEFAULT 0,
    closed_at TIMESTAMP,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP);

CREATE TABLE IF NOT EXISTS tender_entries(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    sale_date DATE NOT NULL, tender_type_id INTEGER,
    amount REAL DEFAULT 0,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY(tender_type_id) REFERENCES tender_types(id));

CREATE TABLE IF NOT EXISTS cash_transactions(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    transaction_date DATE NOT NULL, transaction_type TEXT NOT NULL,
    amount REAL DEFAULT 0, description TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP);

CREATE TABLE IF NOT EXISTS paid_outs(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    paidout_date DATE NOT NULL, description TEXT NOT NULL,
    amount REAL DEFAULT 0, category TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP);

CREATE TABLE IF NOT EXISTS bank_transactions(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    transaction_date DATE NOT NULL, transaction_type TEXT NOT NULL,
    amount REAL DEFAULT 0, description TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP);

CREATE TABLE IF NOT EXISTS day_closing(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    closing_date DATE NOT NULL UNIQUE,
    system_cash REAL DEFAULT 0, actual_cash REAL DEFAULT 0,
    over_short REAL DEFAULT 0, total_sales REAL DEFAULT 0,
    notes TEXT, closed_by TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP);

CREATE TABLE IF NOT EXISTS services(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    service_date DATE NOT NULL, service_type TEXT NOT NULL,
    amount REAL DEFAULT 0, description TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP);

CREATE TABLE IF NOT EXISTS scan_data(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    upload_date DATE NOT NULL, upc TEXT NOT NULL,
    quantity INTEGER DEFAULT 0, total_sales REAL DEFAULT 0,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP);

CREATE TABLE IF NOT EXISTS non_scanned_items(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    item_date DATE NOT NULL, upc TEXT NOT NULL, description TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP);

CREATE TABLE IF NOT EXISTS other_entries(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    entry_date DATE NOT NULL, entry_type TEXT NOT NULL,
    amount REAL DEFAULT 0, description TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP);

CREATE TABLE IF NOT EXISTS shift_notes(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    note_date DATE NOT NULL, shift TEXT, note TEXT NOT NULL, author TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP);

CREATE TABLE IF NOT EXISTS store_daily_reports (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    report_date DATE NOT NULL UNIQUE,
    grocery_tax REAL DEFAULT 0,
    grocery_nontax REAL DEFAULT 0,
    cigarette REAL DEFAULT 0,
    tobacco REAL DEFAULT 0,
    beer REAL DEFAULT 0,
    wine REAL DEFAULT 0,
    soda REAL DEFAULT 0,
    candy REAL DEFAULT 0,
    chip REAL DEFAULT 0,
    novelty REAL DEFAULT 0,
    sales_tax REAL DEFAULT 0,
    regular_volume REAL DEFAULT 0,
    plus_volume REAL DEFAULT 0,
    super_volume REAL DEFAULT 0,
    total_gas_volume REAL DEFAULT 0,
    regular_amount REAL DEFAULT 0,
    plus_amount REAL DEFAULT 0,
    super_amount REAL DEFAULT 0,
    total_gas_amount REAL DEFAULT 0,
    bank_deposits REAL DEFAULT 0,
    atm_loaded REAL DEFAULT 0,
    cash_purchases REAL DEFAULT 0,
    pending_invoices REAL DEFAULT 0,
    credit_card_jobber REAL DEFAULT 0,
    credit_card_bank REAL DEFAULT 0,
    ebt_foodstamp REAL DEFAULT 0,
    customer_account REAL DEFAULT 0,
    cash_expenses REAL DEFAULT 0,
    total_in REAL DEFAULT 0,
    total_out REAL DEFAULT 0,
    short_over REAL DEFAULT 0,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS deli_daily_reports (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    report_date DATE NOT NULL UNIQUE,
    food_sales REAL DEFAULT 0,
    beverage_sales REAL DEFAULT 0,
    other_sales REAL DEFAULT 0,
    sales_tax REAL DEFAULT 0,
    cash_received REAL DEFAULT 0,
    card_received REAL DEFAULT 0,
    expenses REAL DEFAULT 0,
    total_in REAL DEFAULT 0,
    total_out REAL DEFAULT 0,
    short_over REAL DEFAULT 0,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS check_cashing_reports (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    report_date DATE NOT NULL UNIQUE,
    checks_cashed REAL DEFAULT 0,
    fees_collected REAL DEFAULT 0,
    total_transactions INTEGER DEFAULT 0,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS dashboard_settings (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    setting_key TEXT NOT NULL UNIQUE,
    setting_value TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

"""

def init_db():
    conn = get_db()
    conn.executescript(SCHEMA)
    conn.commit()
    conn.close()

def seed_data():
    conn = get_db()
    c = conn.cursor()
    if c.execute("SELECT COUNT(*) FROM store_settings").fetchone()[0] == 0:
        c.execute("INSERT INTO store_settings(store_name,address,city,state,zip_code,phone,tax_rate) VALUES(?,?,?,?,?,?,?)",
                  ("HiStore Demo","123 Main Street","Houston","TX","77001","555-0100",8.25))
    for t in ["Cash","Credit Card","Debit Card","EBT","Check","Store Credit"]:
        c.execute("INSERT OR IGNORE INTO tender_types(name) VALUES(?)",(t,))
    for nm,pr in [("Regular Unleaded",3.299),("Mid-Grade",3.599),("Premium",3.899),("Diesel",3.999)]:
        c.execute("INSERT OR IGNORE INTO fuel_types(name,current_price) VALUES(?,?)",(nm,pr))
    for nm,ro,rt in [("John Smith","Manager",18.50),("Sarah Johnson","Cashier",12.00),("Mike Davis","Cashier",11.50)]:
        if c.execute("SELECT COUNT(*) FROM employees WHERE name=?",(nm,)).fetchone()[0]==0:
            c.execute("INSERT INTO employees(name,role,hourly_rate) VALUES(?,?,?)",(nm,ro,rt))
    items=[
        ("012000161551","Coca-Cola 12oz Can","Beverages",0.50,1.29),
        ("028400064286","Doritos Nacho Cheese","Snacks",2.25,3.99),
        ("052100030524","RedBull Energy Drink","Beverages",1.50,2.99),
        ("072250014052","Newport Cigarettes","Tobacco",5.75,8.99),
        ("041303001806","Gatorade Orange","Beverages",0.75,1.79),
        ("021000658305","Hersheys Chocolate Bar","Candy",0.55,1.19),
        ("012546748234","Budweiser 6-Pack","Beer",4.50,7.99),
        ("038000845086","Tide Pods 16ct","Household",8.99,12.99),
    ]
    for upc,desc,dept,cost,retail in items:
        margin = round(((retail-cost)/retail)*100,2) if retail>0 else 0
        c.execute("INSERT OR IGNORE INTO grocery_items(upc,description,department,cost,retail_price,margin) VALUES(?,?,?,?,?,?)",
                  (upc,desc,dept,cost,retail,margin))
    c.execute("INSERT OR IGNORE INTO daily_sales(sale_date) VALUES(?)",(date.today().isoformat(),))
    conn.commit()
    conn.close()
