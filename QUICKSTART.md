# Quick Start Guide

## Step 1: Get Your Database Password

1. Go to your Supabase project dashboard
2. Navigate to Settings → Database
3. Copy your database password
4. Update `backend/.env` file, replacing `[YOUR-PASSWORD]` with your actual password

## Step 2: Start the Backend

```bash
cd backend
pip install -r requirements.txt
python main.py
```

Backend will run on http://localhost:8000

## Step 3: Start the Frontend

Open a new terminal:

```bash
npm install --include=dev
npm run dev
```

Frontend will run on http://localhost:5173

## Step 4: Login

Open http://localhost:5173 in your browser

Login with:
- Email: `admin@inventory.com`
- Password: `admin123`

## Step 5: Try It Out

1. **Create a Warehouse**: Click "Warehouses" → "Add Warehouse"
2. **Add Locations**: Click "Locations" → "Add Location" (select your warehouse)
3. **Add Products**: Click "Products" → "Add Product"
4. **Create a Receipt**: Click "Receipts" → "New Receipt"
   - Select warehouse, supplier, add product lines
   - Save as Draft
   - Click the green checkmark to Confirm (only visible to Admin)
5. **Check Stock**: Click "Stock Overview" to see updated inventory
6. **View Dashboard**: Click "Dashboard" to see summary and recent movements

## Demo Features to Try

### Smart Query Bar
Type in the search bar at the top:
- "low stock" - Navigate to low stock items
- "stock of [product name]" - View stock for a specific product
- "movements of [product name]" - View movement history for a product

### Stock Operations
1. Create a Receipt (incoming stock)
2. Create a Delivery (outgoing stock)
3. Create a Transfer (move between warehouses)
4. Create an Adjustment (correct inventory errors)

### Reports
- Low Stock: See products below minimum levels
- Stock Ledger: View complete history with running balance
- Movement History: Filter by product, warehouse, date, type
- Dashboard Risk Alerts: See predicted stockouts

## Troubleshooting

**Backend won't start?**
- Make sure you updated the database password in `backend/.env`
- Check that Python 3.9+ is installed

**Frontend won't start?**
- Run `npm install --include=dev` to ensure all dependencies are installed
- Check that Node.js v16+ is installed

**Can't login?**
- The admin user is automatically created in the database
- Make sure the backend is running and connected to Supabase

**Stock not updating?**
- Only CONFIRMED documents update stock
- Drafts don't affect inventory
- Only Admin users can confirm documents

## Next Steps

1. Create Staff user (admin can add via database or add a user management page)
2. Set up your actual products, warehouses, and locations
3. Start tracking inventory!

For full documentation, see README_INVENTORY.md
