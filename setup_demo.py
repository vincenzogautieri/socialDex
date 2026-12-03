from pathlib import Path
import secrets
import os
p=Path(__file__).resolve().parent/'.env'
try:
    fd=os.open(p,os.O_WRONLY|os.O_CREAT|os.O_EXCL,0o600)
except FileExistsError:
    print('Existing .env preserved. Ensure DJANGO_SECRET_KEY is present.')
else:
    with os.fdopen(fd,'w') as f: f.write('DJANGO_SECRET_KEY='+secrets.token_urlsafe(64)+'\nDJANGO_DEBUG=True\n')
    print('Created private .env. Never commit it.')
