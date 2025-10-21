# 🚀 Render Deployment Guide - Vyapaars Backend

## **Deploy to Render (Free Hosting)**

### **Step 1: Prepare Your Code**

Your backend is already deployment-ready! The following files are configured:

- ✅ `render.yaml` - Render configuration
- ✅ `Procfile` - Start command
- ✅ `requirements.txt` - Dependencies
- ✅ `start.py` - Updated for Render

### **Step 2: Deploy to Render**

#### **Option A: Using Render Dashboard**

1. **Go to:** [render.com](https://render.com)
2. **Sign up/Login** with GitHub
3. **Click "New +"** → **"Web Service"**
4. **Connect your GitHub repository**
5. **Configure:**
   - **Name:** `vyapaars-backend`
   - **Runtime:** `Python 3`
   - **Build Command:** `pip install -r requirements.txt`
   - **Start Command:** `python start.py`
   - **Environment Variables:**
     - `HOST=0.0.0.0`
     - `PORT=8000`
     - `SECRET_KEY=your-secret-key-here`
     - `DATABASE_URL=sqlite:///./pos_backend.db`

#### **Option B: Using render.yaml (Recommended)**

1. **Push your code to GitHub**
2. **Go to Render Dashboard**
3. **Click "New +"** → **"Blueprint"**
4. **Paste your repository URL**
5. **Render will automatically use `render.yaml`**

### **Step 3: Environment Variables**

**In Render Dashboard, add these environment variables:**

```
HOST=0.0.0.0
PORT=8000
SECRET_KEY=your-secret-key-here
DATABASE_URL=sqlite:///./pos_backend.db
RENDER=true
```

### **Step 4: Deploy**

1. **Click "Create Web Service"**
2. **Wait for deployment** (2-3 minutes)
3. **Get your URL:** `https://your-app-name.onrender.com`

## **🎯 Start Commands for Render**

### **Build Command:**
```bash
pip install -r requirements.txt
```

### **Start Command:**
```bash
python start.py
```

## **📱 Update Your Android App**

### **Change the IP Address in Your Android App:**

**From (Local):**
```kotlin
private const val BASE_URL = "http://10.0.2.2:8000/"
```

**To (Render):**
```kotlin
private const val BASE_URL = "https://your-app-name.onrender.com/"
```

## **🔍 Test Your Deployed Backend**

### **Health Check:**
```
https://your-app-name.onrender.com/
```

### **API Documentation:**
```
https://your-app-name.onrender.com/docs
```

### **Analytics:**
```
https://your-app-name.onrender.com/api/v1/analytics/sales
```

## **⚡ Render Configuration Files**

### **render.yaml:**
```yaml
services:
  - type: web
    name: vyapaars-backend
    env: python
    plan: free
    buildCommand: pip install -r requirements.txt
    startCommand: python start.py
    envVars:
      - key: HOST
        value: 0.0.0.0
      - key: PORT
        value: 8000
      - key: SECRET_KEY
        generateValue: true
      - key: DATABASE_URL
        value: sqlite:///./pos_backend.db
```

### **Procfile:**
```
web: python start.py
```

## **🚨 Important Notes**

### **Free Tier Limitations:**
- **Sleeps after 15 minutes** of inactivity
- **Takes 30 seconds** to wake up
- **Perfect for development/testing**

### **Production Considerations:**
- **Upgrade to paid plan** for production
- **Use PostgreSQL** instead of SQLite for production
- **Add proper error handling**
- **Set up monitoring**

## **🎉 That's It!**

Your backend will be deployed to Render and accessible worldwide!

**Your Android app can now connect to:**
```
https://your-app-name.onrender.com
```

**Instead of:**
```
http://10.0.2.2:8000
```
