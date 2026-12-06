"""Railway command; uses assigned PORT, one worker, no access logs containing URLs/tokens."""
import os
import uvicorn

if __name__=='__main__':
    port=int(os.environ.get('PORT','8080'))
    if not 1<=port<=65535:raise RuntimeError('Invalid PORT')
    uvicorn.run('cloud.app:create_cloud_app',factory=True,host='0.0.0.0',port=port,workers=1,
                proxy_headers=False,access_log=False,limit_concurrency=12,timeout_keep_alive=5)
