# Notion MCP Setup Guide

## Step 1: Create Notion Integration

1. Go to https://www.notion.so/my-integrations
2. Click **"+ New integration"**
3. Name it **"Career OS"**
4. Select your workspace
5. Under **Capabilities**, ensure these are checked:
   - Read content
   - Update content
   - Insert content
6. Click **Submit**
7. Copy the **Internal Integration Secret** (starts with `ntn_`)

## Step 2: Configure Environment

```bash
cd /Users/thecuriousbox/Life_OS/Career
cp .env.example .env
```

Edit `.env` and paste your token:
```
NOTION_TOKEN=ntn_your_actual_token_here
```

## Step 3: Verify MCP Connection

The `.mcp.json` file is already configured. In Claude Code:
1. Run `/mcp` to see available MCP servers
2. The "notion" server should appear in the list
3. If it shows tools like `mcp__notion__*`, the connection is working

## Step 4: Create a Parent Page in Notion

1. In your Notion workspace, create a new page called **"Career OS"**
2. This will be the parent page for all Career OS databases
3. **Important:** Click the `•••` menu on the page → **"Connections"** → Add **"Career OS"** integration
4. Note the page URL — you'll need the page ID from it

The page ID is the 32-character hex string at the end of the URL:
```
https://www.notion.so/Your-Page-Title-abc123def456...
                                       ^^^^^^^^^^^^^^^^
                                       This is the page ID
```

## Step 5: Create Databases

Run the initialization script:
```bash
python scripts/init_notion_dbs.py
```

This will:
- Create the Achievements, Job Tracker, and Resume Versions databases
- Print the database IDs
- You'll need to add these IDs to your `.env` file

## Step 6: Share Databases with Integration

After creating databases, ensure each one has the Career OS integration connected:
1. Open each database in Notion
2. Click `•••` → **"Connections"** → Verify **"Career OS"** is listed
3. If the databases were created under the Career OS parent page (which has the integration), they should inherit the connection automatically

## Troubleshooting

**MCP server not showing up:**
- Ensure `npx` is available (Node.js installed)
- Check that `.env` has a valid `NOTION_TOKEN`
- Restart Claude Code after editing `.mcp.json`

**"Could not find database" errors:**
- Verify the integration is connected to the database page
- Check that database IDs in `.env` are correct (no extra spaces/newlines)

**Token errors:**
- Ensure token starts with `ntn_`
- Re-generate token if expired
