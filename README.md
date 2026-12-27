# adkix — video ads from your website, in Claude, Codex and Gemini

[adkix.ai](https://adkix.ai) turns a website, an Instagram @account or a one-line idea into a finished short video ad (15 to 60 s, 9:16) for TikTok, Instagram Reels and YouTube Shorts: brand, story ideas, style, cast, script, voice-over, AI-filmed shots, music and titles.

This repo packages the **adkix skill** and the **adkix MCP server** so your AI assistant can make the video with you. It shows every step and **never spends credits without your yes** on a quote (only the small read of your site, at the very start, runs without one). Once the video is finished, it can also schedule it on the social accounts you connected on adkix (on plans that include publishing): it shows you the accounts, the date and the text, and posts only after your yes. It can also make still images for your brand (a post, an ad, a visual): it tells you the price of each one first and draws it only after your yes.

## Install

**Claude Code**
```
/plugin marketplace add deepthix/adkix-plugin
/plugin install adkix@adkix
```

**Any agent that reads skills** (Claude Code, Codex, Cursor…)
```
npx skills add deepthix/adkix-plugin
```

**Gemini CLI**
```
gemini extensions install https://github.com/deepthix/adkix-plugin
```

**MCP only** — remote server, Streamable HTTP: `https://adkix.ai/api/mcp` (OAuth sign-in, or header `Authorization: Bearer adk_live_…`). Listed in the official MCP registry as `ai.adkix/adkix`.

## Your key

No key yet? Just ask: *"make a video of my site with adkix"*. The skill signs you up from the chat (email → 6-digit code) and a new account **starts its video for free**: the brand, the format, the style and the ideas. The story, images, voice and filming use the account's credits; when more are needed, you buy one video or take a plan. Or create a key on https://adkix.ai/compte and set `ADKIX_API_KEY`.

## Links
- Docs, API and OpenAPI: https://adkix.ai/developers
- Pricing: https://adkix.ai/pricing · Examples: https://adkix.ai/examples
- Privacy: https://adkix.ai/confidentialite · Support: contact@deepthix.com
