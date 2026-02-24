# Render Deployment Checklist

Follow these steps in order to deploy your FastAPI E-commerce Backend to Render.

## Pre-Deployment

- [x] All build errors fixed
- [x] Environment variables configured
- [x] requirements.txt created
- [x] render.yaml created
- [x] README.md with full documentation created
- [x] Health check endpoints added
- [x] CORS configured for production
- [x] Database configuration using environment variables

## Deployment Steps

### 1. Push to GitHub

```bash
git add .
git commit -m "Prepare for Render deployment"
git push origin main
```

### 2. Create MySQL Database on Render

1. Go to https://dashboard.render.com/
2. Click "New +" → Select "MySQL"
3. Configure:
   - Name: `ecommerce-mysql-db`
   - Database: `ecommerce`
   - User: `ecommerce_user`
   - Plan: Free
4. Click "Create Database"
5. **IMPORTANT**: Copy the "Internal Database URL" - you'll need this!

### 3. Deploy Web Service (Choose One Method)

#### Method A: Using Blueprint (Recommended - Automated)

1. In Render Dashboard, click "New +" → "Blueprint"
2. Connect your GitHub repository
3. Render will detect `render.yaml` automatically
4. Click "Apply"
5. Wait for services to be created

#### Method B: Manual Setup

1. In Render Dashboard, click "New +" → "Web Service"
2. Connect your GitHub repository
3. Configure:
   - **Name**: `fastapi-ecommerce-backend`
   - **Region**: Oregon (or closest to you)
   - **Branch**: `main`
   - **Runtime**: Python 3
   - **Build Command**: `pip install -r requirements.txt`
   - **Start Command**: `uvicorn app.main:app --host 0.0.0.0 --port $PORT`
   - **Plan**: Free
4. Click "Create Web Service"

### 4. Configure Environment Variables

1. Go to your web service → "Environment" tab
2. Add these environment variables:

| Key | Value | Notes |
|-----|-------|-------|
| `DATABASE_URL` | `<paste-your-mysql-internal-url>` | From step 2 |
| `SECRET_KEY` | `<generate-random-key>` | See below |
| `ALLOWED_ORIGINS` | `https://your-frontend.com,http://localhost:5173` | Update with your frontend URL |
| `ACCESS_TOKEN_EXPIRE_MINUTES` | `30` | Optional |

**Generate SECRET_KEY:**
```bash
python -c "import secrets; print(secrets.token_hex(32))"
```

3. Click "Save Changes"

### 5. Verify Deployment

1. Wait for build to complete (check Logs tab)
2. Once deployed, your API will be at: `https://your-service-name.onrender.com`
3. Test endpoints:
   - Root: `https://your-service-name.onrender.com/`
   - Health: `https://your-service-name.onrender.com/health`
   - Docs: `https://your-service-name.onrender.com/docs`

### 6. Update Frontend

Update your frontend to use the new API URL:

```javascript
// Replace with your actual Render URL
const API_URL = "https://your-service-name.onrender.com";
```

### 7. Update CORS

1. Add your production frontend URL to `ALLOWED_ORIGINS`
2. Go to Render → Your Service → Environment
3. Update `ALLOWED_ORIGINS`: `https://your-frontend.com`
4. Save and redeploy if needed

## Post-Deployment Checklist

- [ ] API is accessible at Render URL
- [ ] `/health` endpoint returns healthy status
- [ ] `/docs` shows API documentation
- [ ] Database connection works
- [ ] Frontend can communicate with backend
- [ ] CORS is configured correctly
- [ ] File uploads work (or plan for cloud storage)
- [ ] Authentication/JWT works

## Important Notes

### Free Tier Limitations
- Services spin down after 15 minutes of inactivity
- First request after spin-down takes 30-60 seconds
- 750 hours/month runtime limit
- Limited database storage

### File Storage Warning
- Uploaded images are stored on server filesystem
- Files are EPHEMERAL on free tier (lost on redeploy)
- **For production**: Use cloud storage (AWS S3, Cloudinary, etc.)

### Database Notes
- Use the "Internal Database URL" for better performance
- Free tier MySQL has limited storage
- Consider upgrading for production use

## Troubleshooting

### Build Fails
- Check Logs tab in Render dashboard
- Verify `requirements.txt` is correct
- Ensure Python version compatibility

### Database Connection Error
- Verify `DATABASE_URL` is set correctly
- Use Internal Database URL, not External
- Check database is running

### CORS Error
- Add your frontend URL to `ALLOWED_ORIGINS`
- Format: `https://domain.com` (no trailing slash)
- Multiple origins: comma-separated

### 502 Bad Gateway
- Service might be starting up (wait 30-60 seconds)
- Check Logs for startup errors
- Verify start command is correct

## Monitoring

### Check Service Health
```bash
curl https://your-service-name.onrender.com/health
```

### View Logs
1. Go to Render Dashboard
2. Select your service
3. Click "Logs" tab
4. Monitor real-time logs

### Performance
- Monitor response times in Logs
- Check database query performance
- Consider upgrading plan for better performance

## Next Steps

1. Set up custom domain (optional)
2. Configure SSL (automatic with Render)
3. Set up monitoring/alerts
4. Plan database backups
5. Implement cloud storage for files
6. Set up CI/CD for automatic deployments
7. Consider upgrading to paid plan for production

## Support

- Render Docs: https://render.com/docs
- FastAPI Docs: https://fastapi.tiangolo.com/
- Check README.md for detailed API documentation
- Review project issues on GitHub

## Quick Commands Reference

```bash
# Generate SECRET_KEY
python -c "import secrets; print(secrets.token_hex(32))"

# Test local server
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

# Check syntax
python -m py_compile app/main.py

# Install dependencies locally
pip install -r requirements.txt

# Git commands
git add .
git commit -m "Update for deployment"
git push origin main
```

---

**Deployment Status**: ⏸️ Ready to Deploy

Once deployed, update this to: ✅ Deployed to Render