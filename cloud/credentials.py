"""Run interactively; passwords are hidden and never written to logs or command arguments."""
import getpass
import json
from pathlib import Path
from .security import password_hash

def main():
    target=Path(input('Private output file outside the deployment package: ').strip()).resolve()
    project=Path(__file__).resolve().parents[1]
    if target.is_relative_to(project) or target.exists():raise SystemExit('Choose a NEW private file outside the project.')
    users={};previous=None
    for username in ['owner','professor']:
        password=getpass.getpass(username+' password (16–256 characters): ')
        if password==previous:raise SystemExit('Use distinct passwords.')
        if getpass.getpass('Confirm password: ')!=password:raise SystemExit('Passwords do not match.')
        users[username]=password_hash(password);previous=password
    target.write_text(json.dumps(users),encoding='utf-8')
    print('Password hashes saved privately. Paste the JSON into SAFESITE_USERS_JSON in Railway; never send passwords in chat.')

if __name__=='__main__':main()
