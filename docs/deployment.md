# Reproduce the Render deployment

The verified prototype is https://motiva-team17-ashley.onrender.com. The source is https://github.com/lexxieliu/17_Motiva, branch main. Deployment results and limitations are in deployment_status.md.

1. Create a free PostgreSQL instance and a free Python web service in the same region. Select the $0 compute options explicitly. The demonstrated setup has no payment card and no paid billing enabled.
2. Connect the public repository, branch main, repository root. Build command: `bash build.sh`. Use the `web:` command from Procfile as the start command, omitting the `web:` prefix. Pin Python 3.12.10.
3. On the host, set private DJANGO_SECRET_KEY, DATABASE_URL (the real internal PostgreSQL connection URL), GEMINI_API_KEY, and public configuration DJANGO_DEBUG=false, DJANGO_ALLOWED_HOSTS=<exact hostname>, DJANGO_CSRF_TRUSTED_ORIGINS=https://<exact hostname>, GEMINI_MODEL=gemini-3.5-flash-lite,gemini-3.1-flash-lite and GEMINI_TIMEOUT_SECONDS=20. Never commit actual values. The reverse proxy must set and sanitize X-Forwarded-Proto.
4. Free Render web services have no shell. To initialize ordinary users, temporarily set private MOTIVA_DEMO_ACCOUNTS to a JSON list of up to three objects containing username and a strong password of at least 12 characters. The startup command creates missing normal users, preserves existing users/passwords and does not create fake AI records. Remove that variable after successful creation. For a local installation, createsuperuser remains an alternative.
5. Verify login, a genuine labeled AI action, editing, reflection, filters/history/API, account isolation and confirmed deletion. Restart/redeploy the web process and verify an existing record remains. Verify HTTPS, static files, Secure/HttpOnly cookies and DEBUG=false.
6. Save actual test results and observed limitations. Do not confuse rule fallback with AI success. Private demo login information should be shared separately with the team/instructor, not placed in the public repository.

The free database expires on the provider's displayed date (January 5, 2027 in this deployment). The free web service sleeps after inactivity. Keep these limits visible during evaluation; do not silently enable billing. See infrastructure_cost_scalability.md for two hosting approaches, hypothetical paid costs and scaling discussion.

Sources: https://render.com/docs/deploy-django, https://render.com/docs/free, https://render.com/docs/postgresql-creating-connecting and https://render.com/docs/ssh.
