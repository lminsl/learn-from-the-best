# Actual Deployment Steps - What YOU Need to Do

**Reality Check**: The application is ready to deploy, but **you** need to execute these steps because they require accounts and credentials I don't have access to.

---

## Prerequisites

Before starting, create accounts at:
1. https://railway.app (Backend + Database)
2. https://vercel.com (Frontend)
3. https://platform.openai.com (for LLM API - Ollama won't work on Railway)

---

## Part 1: Deploy Database & Backend to Railway (~30 mins)

### Step 1: Create Railway Project (2 mins)

```bash
# Install Railway CLI
brew install railway

# Login to Railway
railway login

# Create new project
railway init
```

### Step 2: Add PostgreSQL Database (2 mins)

In Railway dashboard:
1. Click "New" → "Database" → "Add PostgreSQL"
2. Wait for provisioning (~1 minute)
3. Click on PostgreSQL service → "Variables" → Copy `DATABASE_URL`

### Step 3: Enable pgvector (2 mins)

```bash
# Connect to Railway database
railway run psql $DATABASE_URL

# Then in psql:
CREATE EXTENSION vector;
\q
```

### Step 4: Modify Code to Use OpenAI (5 mins)

Since Ollama won't run on Railway, update `backend/app/services/llm.py`:

```python
# Replace the ollama.chat call with:
import openai
import os

openai.api_key = os.getenv("OPENAI_API_KEY")

response = openai.chat.completions.create(
    model="gpt-4",  # or "gpt-3.5-turbo" for cheaper
    messages=[
        {"role": "system", "content": full_system_prompt},
        {"role": "user", "content": query}
    ],
    temperature=0.0
)

return {
    'success': True,
    'response': response.choices[0].message.content,
    'model': 'gpt-4',
    'tokens': {
        'prompt': response.usage.prompt_tokens,
        'completion': response.usage.completion_tokens
    }
}
```

Also add to `requirements.txt`:
```
openai>=1.0.0
```

### Step 5: Deploy Backend to Railway (5 mins)

```bash
# From project root
railway up

# Set environment variables
railway variables set OPENAI_API_KEY=sk-your-key-here
railway variables set API_CORS_ORIGINS=https://your-app.vercel.app

# Railway will auto-deploy from GitHub after this
```

### Step 6: Load Data to Production Database (10 mins)

```bash
# Set production database URL locally
export DATABASE_URL="<your-railway-postgres-url>"

# Activate venv
source venv/bin/activate

# Run deployment script
cd backend
./deploy_to_production.sh $DATABASE_URL
```

This will load all 1,530 content chunks and embeddings.

### Step 7: Verify Backend (2 mins)

```bash
# Get your Railway URL (e.g., xyz.up.railway.app)
railway domain

# Test it
curl https://your-backend.up.railway.app/health
curl https://your-backend.up.railway.app/api/figures
```

---

## Part 2: Deploy Frontend to Vercel (~10 mins)

### Step 1: Install Vercel CLI (1 min)

```bash
npm install -g vercel
```

### Step 2: Deploy (5 mins)

```bash
cd frontend

# Login to Vercel
vercel login

# Deploy
vercel --prod

# When prompted:
# - Set up and deploy? Yes
# - Which scope? Your account
# - Link to existing project? No
# - Project name? learn-from-the-best
# - Directory? ./
# - Override settings? No
```

### Step 3: Set Environment Variable (2 mins)

```bash
# Set backend URL
vercel env add NEXT_PUBLIC_API_URL

# When prompted, enter:
# https://your-backend.up.railway.app

# Redeploy to apply
vercel --prod
```

### Step 4: Update Backend CORS (2 mins)

```bash
# Get your Vercel URL from the deployment output
# e.g., learn-from-the-best.vercel.app

# Update Railway backend
railway variables set API_CORS_ORIGINS=https://your-app.vercel.app

# Railway will auto-redeploy
```

---

## Part 3: Verify Production (~5 mins)

### Test Each Figure:

1. Visit your Vercel URL: `https://your-app.vercel.app`
2. Click on Marcus Aurelius
3. Ask: "How should I deal with difficult people?"
4. Verify you get a response with citations
5. Repeat for Sam Altman and Paul Graham

### If It Works:

🎉 **YOU'RE LIVE!** Your app is publicly accessible.

### If It Doesn't Work:

Check:
- Railway logs: `railway logs`
- Vercel logs: `vercel logs`
- Browser console: F12 → Console tab
- Backend API directly: `curl https://your-backend.up.railway.app/api/figures`

---

## Total Time: ~45 minutes

- Railway setup: 30 mins
- Vercel setup: 10 mins
- Verification: 5 mins

## Total Cost: ~$25-60/month

- Railway PostgreSQL: $5/month
- Railway backend: $5/month
- Vercel: FREE
- OpenAI API: $15-50/month (depending on usage)

---

## Alternative: Use Groq (Free LLM)

Instead of OpenAI, use Groq's free tier:

1. Get API key from https://groq.com
2. Modify `backend/app/services/llm.py` to use Groq API
3. Set `GROQ_API_KEY` in Railway
4. **Cost**: $0/month for LLM (100 requests/day free)

---

## What I've Prepared for You

✅ All configuration files (`railway.json`, `vercel.json`, `Procfile`)
✅ Database deployment script (`deploy_to_production.sh`)
✅ Environment templates (`.env.production.example`)
✅ Step-by-step guide (this file)
✅ Verification scripts
✅ Complete documentation

**You just need to**:
1. Create Railway + Vercel accounts (5 mins)
2. Follow the steps above (45 mins)
3. Your app will be live!

---

Want me to create the OpenAI/Groq integration code changes to make deployment easier?
