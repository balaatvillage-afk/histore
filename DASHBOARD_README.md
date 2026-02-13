# Dashboard Module — Added Features

## New Pages Under "Day Closing" Section

The Dashboard module adds 6 new pages for comprehensive store management:

### 1. 🏪 Store
**URL:** `/dashboard/store/`

**Features:**
- Monthly calendar view showing daily reports
- Each day displays:
  - Inside sales (merchandise total)
  - Gas volume sold
  - Short/Over amount (color-coded: green = over, red = short)
- Monthly summary at top showing:
  - Total merchandise sales
  - Total gas volume
  - Total short/over
- Click any day to enter/edit daily report

**Daily Report Form** (`/dashboard/store/report/<date>`):
- **Merchandise Sales:** Grocery-Tax, Grocery-NonTax, Cigarette, Tobacco, Beer, Wine, Soda, Candy, Chip, Novelty
- **Sales Tax:** Sales tax entry
- **Fuel Sold (Gallons):** Regular, Plus, Super volumes
- **Fuel Sold (Amount):** Regular, Plus, Super dollar amounts
- **Bank Deposits:** Total deposits entry
- **Loaded in ATM:** ATM loading amount
- **Cash Purchases:** Cash purchases and pending invoices
- **Credit Cards:** Jobber invoice and bank-credited batches
- **Food Stamp Reading:** EBT/Foodstamp amount
- **Other Money Paid:** Customer account sales and cash expenses

**Auto-Calculations:**
- Total Grocery = sum of all merchandise categories
- Total Gas Volume = sum of all fuel gallons
- Total IN = merchandise + sales tax + gas sales
- Total OUT = deposits + ATM + purchases + cards + foodstamp + expenses
- Short/Over = Total IN - Total OUT (live updating)

Bottom bar shows: ZReading, Total IN (green), Total OUT (red), Short/Over

### 2. 🍔 Deli
**URL:** `/dashboard/deli/`

**Features:**
- Monthly calendar view for deli operations
- Daily tracking of:
  - Food sales
  - Beverage sales
  - Other sales
  - Sales tax
- Payment tracking:
  - Cash received
  - Card received
  - Expenses
- Auto-calculates: Total IN, Total OUT, Short/Over

### 3. 💵 Check Cashing
**URL:** `/dashboard/check-cashing/`

**Features:**
- Monthly calendar for check cashing service
- Tracks:
  - Total checks cashed (dollar amount)
  - Fees collected
  - Number of transactions
- Monthly summary shows total checks, fees, and transaction count

### 4. 📊 Dashboard Reports
**URL:** `/dashboard/reports/`

**Features:**
- Combined report viewer across all dashboard modules
- Date range selection (start/end dates)
- Shows Store, Deli, and Check Cashing data in one view
- Export capabilities (future enhancement)

### 5. ⚙️ Dashboard Settings
**URL:** `/dashboard/settings/`

**Features:**
- Enable/disable individual dashboard modules
- Settings persist across sessions
- Module visibility control (hidden modules won't show in navigation)

### 6. 📗 QuickBooks Integration
**URL:** `/dashboard/quickbooks/`

**Features:**
- QuickBooks export preparation (coming soon)
- View recent store reports ready for export
- One-click export functionality (in development)
- Will support:
  - Automatic journal entries
  - Bank reconciliation
  - Sales tax tracking
  - Scheduled exports

## Database Tables Added

### `store_daily_reports`
Stores all daily store report data including merchandise sales, fuel sales, and financial transactions.

### `deli_daily_reports`
Stores deli-specific sales and payment data.

### `check_cashing_reports`
Stores check cashing transaction data.

### `dashboard_settings`
Stores module enable/disable settings.

## Navigation

All Dashboard pages are accessible from the left sidebar under a new "Dashboard" section that appears after "Day Closing":

```
Main
  📊 Dashboard

Daily Ops
  ✅ Basic Tasks
  🔒 Day Closing

Dashboard
  🏪 Store
  🍔 Deli
  💵 Check Cashing
  📊 Dashboard Reports
  ⚙️ Dashboard Settings
  📗 QuickBooks

Inventory
  ...
```

## Technical Details

**Blueprints Added:**
- `dashboard_store.py`
- `dashboard_deli.py`
- `dashboard_check_cashing.py`
- `dashboard_reports.py`
- `dashboard_settings.py`
- `dashboard_quickbooks.py`

**URL Prefixes:**
- `/dashboard/store/`
- `/dashboard/deli/`
- `/dashboard/check-cashing/`
- `/dashboard/reports/`
- `/dashboard/settings/`
- `/dashboard/quickbooks/`

**JavaScript Features:**
- Live calculation updates (no page refresh needed)
- Previous/Next day navigation
- Color-coded short/over indicators
- Form validation

## Screenshots Match

The implementation matches your uploaded screenshots:
1. **Calendar view** (Screenshot 1) — Shows monthly grid with Inside sales, Gas Vol, and Short/over
2. **Daily report form** (Screenshot 2) — Two-column layout with all fields, live calculations in bottom bar

All monetary values auto-calculate as you type, matching the exact behavior shown in your screenshots.
