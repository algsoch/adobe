# Adobe Express Add-on Setup

## Files Created

1. **`.add-on-com.adobe.manifest.json`** - Adobe Express add-on manifest
2. **`.add-on-dev.json`** - Development environment configuration
3. **`manifest.json`** - Package manifest
4. **`index.html`** - Entry point (redirects to dev server)

## How to Add to Adobe Express

### Option 1: Using Adobe CLI (Recommended)

1. **Install Adobe CLI** (if not already installed):
   ```bash
   npm install -g @adobe/ccx-cli
   ```

2. **Start your dev servers**:
   ```bash
   # Terminal 1: Backend
   cd backend/app && python3 main.py
   
   # Terminal 2: Frontend
   cd frontend && npm run dev
   ```

3. **Add to Adobe Express**:
   ```bash
   # From the project root
   ccx add-on add /Users/viclkykumar/Documents/adobe_hack
   ```

4. **Open Adobe Express** and find your add-on in the Add-ons panel

### Option 2: Using Developer Mode in Adobe Express

1. **Open Adobe Express** in your browser

2. **Enable Developer Mode**:
   - Go to Settings → Advanced → Enable Developer Mode
   - Or use URL: `https://new.express.adobe.com/?devMode=true`

3. **Add Development Add-on**:
   - Click on Add-ons (⊕) in the left sidebar
   - Click "Add development add-on"
   - Paste this path: `/Users/viclkykumar/Documents/adobe_hack`
   - Or paste the dev server URL: `http://localhost:5173`

4. **Your add-on should now appear** in the Add-ons panel

## Development Environment Configuration

The `.add-on-dev.json` file tells Adobe Express where your development server is running:

```json
{
  "server": {
    "port": 5173,
    "hostname": "localhost",
    "protocol": "http"
  }
}
```

## Manifest Configuration

The `.add-on-com.adobe.manifest.json` defines your add-on:

```json
{
  "id": "brand-compliance-checker",
  "name": "Brand Compliance Checker",
  "version": "1.0.0",
  "manifestVersion": 1,
  "requirements": {
    "apps": [
      {
        "name": "Express",
        "apiVersion": 1
      }
    ]
  },
  "entryPoints": [
    {
      "type": "panel",
      "id": "compliance-panel",
      "label": {
        "default": "Brand Compliance"
      }
    }
  ]
}
```

## Troubleshooting

### "Invalid development environment" error

**Fix**: Make sure:
1. ✅ Frontend dev server is running on port 5173
2. ✅ All manifest files are in the project root
3. ✅ The path you provide to Adobe Express is correct

### Add-on not showing up

**Fix**: 
1. Refresh Adobe Express
2. Check browser console for errors
3. Verify dev server is accessible at `http://localhost:5173`

### CORS errors

**Fix**: The Vite config already has proper CORS settings. If issues persist, check backend CORS configuration in `backend/app/main.py`

## Quick Test

Test your setup by visiting: `http://localhost:5173` in a browser. You should see the Brand Compliance app.

## Production Build

When ready to publish:

```bash
cd frontend
npm run build
```

The built files will be in `frontend/dist/` and ready for Adobe Express packaging.
