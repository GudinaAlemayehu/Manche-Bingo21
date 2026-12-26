# Deploy the Telegram bot on Railway

1. Open Railway and create a new project.
2. Choose **Deploy from GitHub repo** and select `GudinaAlemayehu/Manche-Bingo21`.
3. Set the service variables:
   - `TELEGRAM_BOT_TOKEN` — the bot token from BotFather
   - `MANCH_BOT_DATABASE` — `/data/manche_users.db`
4. Add a Railway volume mounted at `/data`.
5. Deploy the `main` branch.
6. In Telegram, open your bot and send `/start`.

Do not add `TELEGRAM_BOT_TOKEN` to GitHub or commit it to the repository.
