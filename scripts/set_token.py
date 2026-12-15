"""Enter the new bot token on the server without echoing it or committing it."""
from getpass import getpass
from pathlib import Path
import os
import re
import tempfile

root = Path(__file__).resolve().parents[1]
path = root / '.env'
secret = getpass('RED bot tokeni: ').strip()
if not re.fullmatch(r'[0-9]+:[A-Za-z0-9_-]{20,}', secret):
    raise SystemExit('Token formati mos emas. Saqlanmadi.')
source = path.read_text() if path.exists() else (root / '.env.example').read_text()
lines = [line for line in source.splitlines() if line.split('=', 1)[0].strip() != 'TELEGRAM_BOT_TOKEN']
lines.append('TELEGRAM_BOT_TOKEN=' + secret)
fd, temp = tempfile.mkstemp(prefix='.env-temp-', dir=root)
try:
    with os.fdopen(fd, 'w') as stream:
        stream.write('\n'.join(lines) + '\n')
        stream.flush()
        os.fsync(stream.fileno())
    os.replace(temp, path)
finally:
    if os.path.exists(temp):
        os.unlink(temp)
print('RED tokeni saqlandi.')
