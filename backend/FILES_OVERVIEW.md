# 📁 Backend Files Overview - What Each File Does

## **🚀 ESSENTIAL FILES (Don't Touch These)**

### **1. `main.py` - Main Backend Server**
- **What it does:** Creates the main API server that your Android app connects to
- **Contains:** All the API endpoints (health check, device registration, data sync, analytics)
- **Your app uses:** `POST /api/v1/devices/register`, `POST /api/v1/sync/batch`, `GET /api/v1/analytics/*`

### **2. `start.py` - Start the Server**
- **What it does:** Starts your backend server on port 8000
- **How to use:** Run `python start.py` to start the server
- **What you see:** Server logs and "Uvicorn running on http://0.0.0.0:8000"

### **3. `database.py` - Database Connection**
- **What it does:** Sets up the SQLite database where your app data is stored
- **Creates:** `pos_backend.db` file with all your data
- **Don't touch:** This is automatically configured

### **4. `models.py` - Database Tables**
- **What it does:** Defines the database tables (Device, Product, Sale, Account, etc.)
- **Stores:** Your app's sales data, inventory, customer accounts
- **Don't touch:** This is automatically configured

### **5. `schemas.py` - Data Formats**
- **What it does:** Defines the data formats for API requests and responses
- **Used by:** Your Android app to send data in the correct format
- **Don't touch:** This is automatically configured

## **🔧 SERVICE FILES (Handle Specific Tasks)**

### **6. `auth.py` - User Authentication**
- **What it does:** Handles device registration and authentication tokens
- **Used when:** Your Android app registers and gets a token for API access

### **7. `sync_service.py` - Data Sync Processing**
- **What it does:** Processes data sent from your Android app (sales, inventory, accounts)
- **Used when:** Your app sends data via `POST /api/v1/sync/batch`

### **8. `csv_service.py` - CSV File Handling**
- **What it does:** Handles product CSV files (upload, download, metadata)
- **Used for:** Managing your product catalog

### **9. `analytics_service.py` - Data Analytics**
- **What it does:** Generates analytics reports from your app data
- **Used for:** Viewing sales reports, inventory stats, customer data

### **10. `feature_flags_service.py` - App Configuration**
- **What it does:** Manages feature flags for your Android app
- **Used for:** Enabling/disabling features in your app remotely

## **📋 CONFIG FILES (Setup and Dependencies)**

### **11. `requirements.txt` - Python Dependencies**
- **What it does:** Lists all Python packages needed to run the backend
- **How to use:** Run `pip install -r requirements.txt` to install dependencies

### **12. `README.md` - Simple Guide**
- **What it does:** Explains how to use the backend
- **Contains:** Quick start instructions and troubleshooting

## **📊 DATA FILES (Your App Data)**

### **13. `pos_backend.db` - Database File**
- **What it does:** SQLite database file containing all your app data
- **Contains:** Sales, inventory, customers, devices, sync history
- **Auto-created:** When you first start the backend

### **14. `assets/products.csv` - Product Catalog**
- **What it does:** Contains your product data (names, prices, barcodes)
- **Used by:** Your Android app to download product information

## **🗂️ FOLDERS**

### **15. `assets/` - Data Files**
- **Contains:** CSV files, product data, version information
- **Used for:** Storing and managing your product catalog

### **16. `__pycache__/` - Python Cache**
- **What it does:** Python bytecode cache for faster loading
- **Don't touch:** Automatically generated

## **🎯 HOW TO USE YOUR BACKEND**

### **Step 1: Start the Server**
```bash
cd backend
python start.py
```

### **Step 2: Test the Server**
Open browser: `http://localhost:8000/docs`

### **Step 3: Connect Your Android App**
- Use IP: `http://10.0.2.2:8000` (for emulator)
- Register device: `POST /api/v1/devices/register`
- Send data: `POST /api/v1/sync/batch`
- View data: `GET /api/v1/analytics/*`

## **📱 ANDROID APP CONNECTION**

Your Android app needs to:
1. **Add network permissions** to AndroidManifest.xml
2. **Add Retrofit dependencies** to build.gradle.kts
3. **Create ApiClient** with IP `http://10.0.2.2:8000`
4. **Call the endpoints** to register and sync data

## **🔍 VIEWING YOUR DATA**

- **API Documentation:** `http://localhost:8000/docs`
- **Sales Analytics:** `GET /api/v1/analytics/sales`
- **Inventory Analytics:** `GET /api/v1/analytics/inventory`
- **Account Analytics:** `GET /api/v1/analytics/accounts`
- **Device Analytics:** `GET /api/v1/analytics/devices`

## **That's It!**
Your backend is now clean and simple. Just run `python start.py` and you're ready to go! 🚀
