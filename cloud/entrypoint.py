"""Initialize the dedicated Railway mount, then drop privileges before running Python."""
import os
from pathlib import Path

if __name__=='__main__':
    mount=Path(os.environ.get('RAILWAY_VOLUME_MOUNT_PATH','')).resolve()
    if str(mount)!='/data' or not os.path.ismount(mount):
        raise SystemExit('A persistent Railway volume mounted at /data is required.')
    os.umask(0o077)
    if os.getuid()==0:
        # Only the mount root needs ownership; files created by this service already use UID 10001.
        os.chown('/data',10001,10001)
        os.setgroups([]);os.setgid(10001);os.setuid(10001)
    os.execvp('python',['python','-m','cloud.start'])
