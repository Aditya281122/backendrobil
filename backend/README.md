# 🚀 Vyapaars Backend - Simple Guide

## **What This Backend Does**
This backend receives data from your Android app and stores it in a database. It's like a server that your app talks to.

## **Quick Start (3 Steps)**

### **Step 1: Start the Backend**
```bash
cd backend
python start.py
```
**You should see:** `INFO: Uvicorn running on http://0.0.0.0:8000`

### **Step 2: Test the Backend**
```bash
python test_connection.py
```
**You should see:** `✅ Backend is working!`

### **Step 3: View Your Data**
Open browser: `http://localhost:8000/docs`
- This shows all the endpoints your app can use
- You can test them directly here

## **How Your Android App Connects**

### **In Your Android App:**
1. **Use this IP address:** `http://10.0.2.2:8000` (for emulator)
2. **Send data to:** `POST /api/v1/sync/batch`
3. **Check data at:** `GET /api/v1/analytics/*`

### **Example Android Code:**
```kotlin
// In your Android app
val apiClient = ApiClient("http://10.0.2.2:8000/")
val response = apiClient.syncBatch(saleData)
```

## **Files in This Folder**

### **Core Files (Don't Touch These)**
- `main.py` - Main backend server
- `database.py` - Database connection
- `models.py` - Database tables
- `schemas.py` - Data formats
- `auth.py` - User authentication
- `sync_service.py` - Handles app data sync
- `csv_service.py` - Handles CSV files
- `analytics_service.py` - Shows data analytics
- `feature_flags_service.py` - App configuration

### **Test Files (Use These to Test)**
- `test_connection.py` - Test if backend works
- `test_app_data_sync.py` - Test data sync
- `get_auth_token.py` - Get authorization token

### **Config Files**
- `requirements.txt` - Python packages needed
- `start.py` - Starts the server
- `alembic.ini` - Database migrations
- `env.example` - Environment variables

### **Data Files**
- `assets/products.csv` - Product data
- `pos_backend.db` - Database file (auto-created)

## **Common Commands**

```bash
# Start backend
python start.py

# Test connection
python test_connection.py

# Test data sync
python test_app_data_sync.py

# Get auth token
python get_auth_token.py
```

## **Troubleshooting**

### **Backend won't start?**
```bash
pip install -r requirements.txt
python start.py
```

### **Android app can't connect?**
- Use `http://10.0.2.2:8000` not `localhost:8000`
- Add internet permission to AndroidManifest.xml
- Add Retrofit dependencies to build.gradle.kts

### **Data not syncing?**
- Check if backend is running
- Check Android app logs for errors
- Test with `python test_app_data_sync.py`

## **That's It!**
Your backend is now clean and simple. Just run `python start.py` and you're ready to go! 🎉