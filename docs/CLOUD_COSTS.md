# Railway resource and cost estimate

Checked 7 December 2026 against [Railway pricing](https://docs.railway.com/pricing). Hobby has a $5/month minimum credited against usage: $3 usage costs $5 total; $8 usage costs $8 total. Current listed rates: RAM $10/GB-month, CPU $20/vCPU-month, volume $0.15/GB-month, egress $0.05/GB. Taxes, backup usage and plan changes may add cost. Recheck the account quote before activation.

For a low-traffic professor demonstration, plan provisionally for **$5–15/month**, not a guarantee. Suggested approval: Hobby plus a $20 usage ceiling and $10 early alert, configured and verified in the account before use. A platform hard usage limit may stop the demonstration and may not eliminate subscription/storage/tax charges. See [cost controls](https://docs.railway.com/pricing/cost-control). No spending control has been configured yet because no service/account has been activated.

## Measurements and assumptions

Windows CPU-only benchmark of the actual checkpoint, synthetic 640×480 input: 17.49 MiB baseline, 223.94 MiB after loading, 353.96 MiB peak process RSS; 6.27 s model loading; 5.80 s first inference, 4.66 CPU-seconds. This measures operability on the owner's machine, not accuracy, Linux container memory or guaranteed hosted latency. Subsequent warm inferences can differ substantially. Full application requests and concurrent uploads increase memory beyond this isolated benchmark.

Start with one worker, one replica, approximately 1 vCPU and 2 GB memory limit for headroom. A memory **limit** is not measured consumption: continuously consuming 2 GB would cost roughly $20/month for RAM alone at current rates. An illustrative average 0.5 GB uses about $5/month RAM; 1,000 inferences at 4.66 CPU-seconds each use about 1.3 CPU-hours (roughly $0.04 at a 730-hour month rate), excluding startup, idle/server work and other CPU usage. Actual CPU and RAM bills must be measured in Railway.

The model is 5.25 MiB. Start with a 1 GB persistent volume if the plan permits. Two stored photograph variants per inspection can consume substantially more than the model: e.g. 100 inspections × 2 variants × 1 MB averages about 200 MB before database, model and backups. These are assumptions, not a limit enforced on the total dataset. Monitor storage; no automatic record deletion is enabled.

The Linux CPU dependency resolver succeeded for Python 3.13/x86-64. The torch CPU wheel alone is approximately 210 MB compressed; the complete image will be much larger than the model. Budget roughly **1–2 GB uncompressed image storage as an estimate** until an actual Docker build reports its size. No Docker engine was installed on this limited-resource PC. The final Linux image size, Linux RSS, Railway build compatibility and cold-start latency remain unmeasured.

The headless Ultralytics/OpenCV packages avoid GUI libraries; torch/torchvision are explicit CPU versions. An upstream dependency includes the small `nvidia-ml-py` Python NVML bindings, which are not CUDA, GPU drivers or a GPU runtime. No GPU hardware/service is requested. Docker is used by the hosting build, not as a desktop service. See [Ultralytics headless installation guidance](https://docs.ultralytics.com/quickstart/).
