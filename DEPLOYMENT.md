# TradingAgents API Deployment Guide

## Prerequisites

- GitHub account
- Railway account (free tier available) or Render account

## Option 1: Deploy to Railway (Recommended)

### Step 1: Prepare Repository

```bash
cd /home/ubuntu/tradingagents-api
git init
git add .
git commit -m "Initial commit"
gh repo create tradingagents-api --public --source=. --remote=origin --push
```

### Step 2: Deploy on Railway

1. Go to https://railway.app/
2. Click "New Project"
3. Select "Deploy from GitHub repo"
4. Choose `tradingagents-api` repository
5. Railway will auto-detect Dockerfile and deploy

### Step 3: Set Environment Variables

In Railway dashboard, add these environment variables:

```
OPENAI_API_KEY=your_openai_api_key_here
ALPHA_VANTAGE_API_KEY=your_alpha_vantage_key_here (optional)
PORT=8000
```

### Step 4: Get Public URL

Railway will provide a public URL like: `https://tradingagents-api-production.up.railway.app`

Copy this URL for the next step.

## Option 2: Deploy to Render

### Step 1: Push to GitHub (same as above)

### Step 2: Deploy on Render

1. Go to https://render.com/
2. Click "New +" → "Web Service"
3. Connect your GitHub repository
4. Configure:
   - **Name**: tradingagents-api
   - **Environment**: Docker
   - **Plan**: Free
   - **Build Command**: (leave empty, uses Dockerfile)
   - **Start Command**: `python main.py`

### Step 3: Set Environment Variables

Add in Render dashboard:

```
OPENAI_API_KEY=your_openai_api_key_here
ALPHA_VANTAGE_API_KEY=your_alpha_vantage_key_here (optional)
PORT=8000
```

### Step 4: Get Public URL

Render provides URL like: `https://tradingagents-api.onrender.com`

## Update Web Application

After deploying Python API, update the web application:

1. Go to your web project settings
2. Add environment variable:
   ```
   PYTHON_API_URL=https://your-deployed-api-url.com
   ```
3. Redeploy web application

## Verify Deployment

Test the API:

```bash
curl https://your-api-url.com/health
curl -X POST https://your-api-url.com/api/quick-test
```

Expected response:
```json
{
  "success": true,
  "output": "... test results ..."
}
```

## Cost Estimate

### Railway Free Tier
- $5 free credits per month
- ~500 hours of runtime
- Suitable for demo/testing

### Render Free Tier
- Free forever
- Spins down after 15 minutes of inactivity
- Cold start takes 30-60 seconds

### Recommended for Production
- Railway Hobby Plan: $5/month
- Render Starter Plan: $7/month
- AWS Lambda: Pay per request (~$0.20 per 1M requests)

## Troubleshooting

### API returns 500 error
- Check environment variables are set correctly
- Check logs in Railway/Render dashboard
- Verify OPENAI_API_KEY is valid

### Slow response times
- Free tier services may have cold starts
- Consider upgrading to paid tier
- Use Railway for better performance on free tier

### Out of memory
- TradingAgents requires ~512MB RAM minimum
- Free tiers may be limited
- Upgrade to paid tier if needed

## Security Notes

1. **Never commit .env file** - Use platform environment variables
2. **Rotate API keys** regularly
3. **Enable rate limiting** in production (already implemented in code)
4. **Monitor usage** to avoid unexpected costs

## Support

For issues:
- Railway: https://railway.app/help
- Render: https://render.com/docs
- TradingAgents: https://github.com/TauricResearch/TradingAgents/issues

