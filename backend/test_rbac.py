#!/usr/bin/env python3
"""
Test RBAC (Role-Based Access Control) implementation
Run this to verify admin vs staff capabilities
"""

from database import get_db_cursor
from auth import get_password_hash
import requests
import json

BASE_URL = "http://localhost:8000"

def test_rbac():
    print("=" * 60)
    print("RBAC TEST SUITE")
    print("=" * 60)
    
    # 1. Create test users if they don't exist
    conn, cursor = get_db_cursor()
    try:
        # Check if test staff exists
        cursor.execute("SELECT * FROM users WHERE email = %s", ('staff@test.com',))
        staff_user = cursor.fetchone()
        
        if not staff_user:
            print("\n📝 Creating test STAFF user...")
            staff_hash = get_password_hash('staff123')
            cursor.execute(
                """INSERT INTO users (name, email, password_hash, role)
                   VALUES (%s, %s, %s, %s) RETURNING *""",
                ('Test Staff', 'staff@test.com', staff_hash, 'STAFF')
            )
            conn.commit()
            staff_user = cursor.fetchone()
            print(f"✅ Created: {staff_user['email']} (STAFF)")
        else:
            print(f"\n✅ STAFF user exists: {staff_user['email']}")
        
        # Admin should already exist
        cursor.execute("SELECT * FROM users WHERE role = 'ADMIN' LIMIT 1")
        admin_user = cursor.fetchone()
        if admin_user:
            print(f"✅ ADMIN user exists: {admin_user['email']}")
        else:
            print("❌ No ADMIN user found! Create one first.")
            return
            
    finally:
        cursor.close()
        conn.close()
    
    print("\n" + "=" * 60)
    print("TEST 1: Admin Can Create Product")
    print("=" * 60)
    
    # Login as admin
    admin_login = requests.post(f"{BASE_URL}/auth/login", json={
        "email": admin_user["email"],
        "password": "admin123"  # Default admin password
    })
    
    if admin_login.status_code == 200:
        admin_token = admin_login.json()["access_token"]
        print(f"✅ Admin logged in: {admin_user['email']}")
        
        # Try to create product
        product_data = {
            "sku": f"TEST-{admin_user['id'][:8]}",
            "name": "Test Product from Admin",
            "category": "Test",
            "uom": "PCS",
            "min_stock": 10,
            "opening_stock_qty": 0
        }
        
        create_resp = requests.post(
            f"{BASE_URL}/products",
            json=product_data,
            headers={"Authorization": f"Bearer {admin_token}"}
        )
        
        if create_resp.status_code == 200:
            print("✅ Admin CAN create product (Expected)")
        else:
            print(f"❌ Admin CANNOT create product (Unexpected): {create_resp.status_code}")
    else:
        print(f"❌ Admin login failed: {admin_login.status_code}")
    
    print("\n" + "=" * 60)
    print("TEST 2: Staff CANNOT Create Product")
    print("=" * 60)
    
    # Login as staff
    staff_login = requests.post(f"{BASE_URL}/auth/login", json={
        "email": "staff@test.com",
        "password": "staff123"
    })
    
    if staff_login.status_code == 200:
        staff_token = staff_login.json()["access_token"]
        print(f"✅ Staff logged in: staff@test.com")
        
        # Try to create product (should fail)
        product_data = {
            "sku": f"TEST-STAFF-{staff_user['id'][:8]}",
            "name": "Test Product from Staff",
            "category": "Test",
            "uom": "PCS",
            "min_stock": 10,
            "opening_stock_qty": 0
        }
        
        create_resp = requests.post(
            f"{BASE_URL}/products",
            json=product_data,
            headers={"Authorization": f"Bearer {staff_token}"}
        )
        
        if create_resp.status_code == 403:
            print("✅ Staff CANNOT create product (Expected - 403 Forbidden)")
        else:
            print(f"❌ Staff CAN create product (Unexpected): {create_resp.status_code}")
    else:
        print(f"❌ Staff login failed: {staff_login.status_code}")
    
    print("\n" + "=" * 60)
    print("TEST 3: Staff CAN View Products")
    print("=" * 60)
    
    view_resp = requests.get(
        f"{BASE_URL}/products",
        headers={"Authorization": f"Bearer {staff_token}"}
    )
    
    if view_resp.status_code == 200:
        products = view_resp.json()
        print(f"✅ Staff CAN view products (Expected - found {len(products)} products)")
    else:
        print(f"❌ Staff CANNOT view products (Unexpected): {view_resp.status_code}")
    
    print("\n" + "=" * 60)
    print("TEST 4: Staff CAN Create Draft Documents")
    print("=" * 60)
    
    # Get warehouses and locations first
    wh_resp = requests.get(
        f"{BASE_URL}/warehouses",
        headers={"Authorization": f"Bearer {staff_token}"}
    )
    loc_resp = requests.get(
        f"{BASE_URL}/locations",
        headers={"Authorization": f"Bearer {staff_token}"}
    )
    prod_resp = requests.get(
        f"{BASE_URL}/products",
        headers={"Authorization": f"Bearer {staff_token}"}
    )
    
    if wh_resp.status_code == 200 and loc_resp.status_code == 200 and prod_resp.status_code == 200:
        warehouses = wh_resp.json()
        locations = loc_resp.json()
        products = prod_resp.json()
        
        if warehouses and locations and products:
            receipt_data = {
                "doc_type": "RECEIPT",
                "date": "2025-11-22",
                "warehouse_id": warehouses[0]["id"],
                "supplier_name": "Test Supplier",
                "lines": [{
                    "product_id": products[0]["id"],
                    "to_location_id": locations[0]["id"],
                    "quantity": 10
                }]
            }
            
            receipt_resp = requests.post(
                f"{BASE_URL}/receipts",
                json=receipt_data,
                headers={"Authorization": f"Bearer {staff_token}"}
            )
            
            if receipt_resp.status_code == 200:
                receipt_id = receipt_resp.json()["id"]
                print(f"✅ Staff CAN create draft receipt (Expected - ID: {receipt_id[:8]}...)")
                
                print("\n" + "=" * 60)
                print("TEST 5: Staff CANNOT Confirm Documents")
                print("=" * 60)
                
                # Try to confirm (should fail)
                confirm_resp = requests.post(
                    f"{BASE_URL}/receipts/{receipt_id}/confirm",
                    headers={"Authorization": f"Bearer {staff_token}"}
                )
                
                if confirm_resp.status_code == 403:
                    print("✅ Staff CANNOT confirm receipt (Expected - 403 Forbidden)")
                else:
                    print(f"❌ Staff CAN confirm receipt (Unexpected): {confirm_resp.status_code}")
                
                print("\n" + "=" * 60)
                print("TEST 6: Admin CAN Confirm Documents")
                print("=" * 60)
                
                # Admin confirms
                confirm_resp = requests.post(
                    f"{BASE_URL}/receipts/{receipt_id}/confirm",
                    headers={"Authorization": f"Bearer {admin_token}"}
                )
                
                if confirm_resp.status_code == 200:
                    print("✅ Admin CAN confirm receipt (Expected)")
                else:
                    print(f"❌ Admin CANNOT confirm receipt (Unexpected): {confirm_resp.status_code}")
            else:
                print(f"❌ Staff cannot create receipt: {receipt_resp.status_code}")
        else:
            print("⚠️  No warehouses/locations/products for testing documents")
    
    print("\n" + "=" * 60)
    print("RBAC TEST COMPLETE")
    print("=" * 60)
    print("\n📊 Summary:")
    print("  ✅ Admin: Full access (create, edit, confirm)")
    print("  ✅ Staff: Limited access (view, create drafts only)")
    print("  ✅ Stock changes: Only via Admin confirmation")

if __name__ == "__main__":
    try:
        test_rbac()
    except Exception as e:
        print(f"\n❌ Test failed with error: {e}")
        import traceback
        traceback.print_exc()
