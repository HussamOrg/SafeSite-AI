"""Measure local CPU resource use without reading or writing inspection records."""
import json
import os
import threading
import time
from pathlib import Path
import psutil
from PIL import Image

def main():
    process=psutil.Process();samples=[];stop=threading.Event()
    def monitor():
        while not stop.is_set():samples.append(process.memory_info().rss);stop.wait(.02)
    thread=threading.Thread(target=monitor);thread.start()
    baseline=process.memory_info().rss;start=time.perf_counter()
    from backend.app.inference import InferenceService
    service=InferenceService();service.load()
    if service.model is None:raise RuntimeError('Model unavailable')
    loaded=process.memory_info().rss;load_seconds=time.perf_counter()-start;load_peak=max(samples)
    cpu=process.cpu_times();start=time.perf_counter()
    detections,ms=service.predict(Image.new('RGB',(640,480),'gray'),.25,640)
    wall=time.perf_counter()-start;after=process.cpu_times();stop.set();thread.join()
    result={'platform':os.name,'baseline_mib':round(baseline/2**20,2),'loaded_mib':round(loaded/2**20,2),'load_peak_mib':round(load_peak/2**20,2),'peak_mib':round(max(samples)/2**20,2),'load_seconds':round(load_seconds,2),'inference_ms':ms,'inference_cpu_seconds':round(after.user+after.system-cpu.user-cpu.system,2),'inference_wall_seconds':round(wall,2),'supported_detections':len(detections),'image':'synthetic 640x480; execution benchmark, not accuracy'}
    Path('test-artifacts/cloud/resources.json').write_text(json.dumps(result,indent=2),encoding='utf-8');print(json.dumps(result,indent=2))

if __name__=='__main__':main()
