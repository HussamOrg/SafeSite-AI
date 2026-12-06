"""Make the isolated cloud build a clearly labelled manual management demonstration."""
import json
import sys
from pathlib import Path

def prepare(root):
    root=Path(root).resolve()
    if not (root/'.cloud-package').exists():raise RuntimeError('Only an isolated build may be transformed.')
    backend=root/'backend/app/main.py'
    code=backend.read_text(encoding='utf-8')
    code=code.replace("'/api/inspections/analyze'","'/api/inspections/manual'")
    code=code.replace("detections, elapsed = ai.predict(image, config['confidence'], config['image_size'])","detections, elapsed = [], 0.0  # Manual evidence capture; no model or inference.")
    code=code.replace("outcome, assessment = assess(detections, config)","outcome, assessment = 'Unable to Verify', 'Manual management demonstration: AI inference was not performed.'")
    backend.write_text(code,encoding='utf-8')
    main=root/'frontend/src/main.tsx';code=main.read_text(encoding='utf-8')
    code=code.replace('"/inspections/analyze"','"/inspections/manual"').replace('!file || busy || !settings.model_ready','!file || busy')
    for old,new in {
        '"Analyze image"':'"Create manual inspection"',
        '"Analyzing on CPU…"':'"Preparing evidence…"',
        '"New AI inspection"':'"New manual inspection"',
        '"Checking model"':'"AI disabled in cloud demo"',
        '"Analysis complete. Review the evidence, then save the inspection."':'"Manual evidence prepared; no AI analysis performed. Review and save."',
    }.items():code=code.replace(old,new)
    code=code.replace('<ErrorBox message="AI model is unavailable. Check server logs and model configuration."/>','<p className="notice">{t("demo_notice")}</p>')
    code=code.replace('<div className="topbar-right">','<div className="topbar-right">')
    code=code.replace('<main', '<main',1)
    code=code.replace('<CloudAccount/>','<CloudAccount/><strong className="demo-label">{t("demo_short")}</strong>')
    main.write_text(code,encoding='utf-8')
    texts={
      'demo_notice':['Academic management demo — no AI model or automated detection is deployed. Upload non-sensitive evidence, save the inspection and add findings manually. Actual AI inference remains available in the local presentation.','عرض أكاديمي للإدارة — لا يوجد نموذج ذكاء اصطناعي أو رصد آلي في النسخة السحابية. ارفع أدلة غير حساسة واحفظ الفحص وأضف النتائج يدوياً. التحليل الفعلي متاح في النسخة المحلية للعرض.'],
      'demo_short':['Management demo · No AI','عرض إداري · دون ذكاء اصطناعي'],
      'ui_new_ai_inspection_a8dca0':['New manual inspection','فحص يدوي جديد'],
      'ui_cpu__1e1382':['Mode: ','الوضع: '],
      'ui_a_local_yolo_model_detects_people_hardhats_sa_b92a14':['This cloud demonstration contains no model or automated detections. Evidence is reviewed manually; the local version demonstrates real YOLO inference.','لا تتضمن النسخة السحابية نموذجاً أو رصداً آلياً. تُراجع الأدلة يدوياً؛ وتعرض النسخة المحلية تحليل YOLO الفعلي.'],
      'cloud_attribution_text':['This management-only deployment contains no model weights, training dataset or Ultralytics runtime. Application source is available under AGPL-3.0 through the source link. Model provenance applies only to the separate local AI version.','لا يتضمن هذا العرض الإداري أوزان نموذج أو بيانات تدريب أو بيئة Ultralytics. تتوفر شيفرة التطبيق بترخيص AGPL-3.0 عبر رابط المصدر. تخص وثائق النموذج نسخة الذكاء الاصطناعي المحلية المنفصلة.'],
    }
    replacements={'Analyze image':['Create manual inspection','إنشاء فحص يدوي'],'Analyzing on CPU…':['Preparing evidence…','جارٍ تجهيز الأدلة…'],'Analysis complete. Review the evidence, then save the inspection.':['Manual evidence prepared; no AI analysis performed. Review and save.','تم تجهيز الأدلة يدوياً دون تحليل آلي. راجع الفحص واحفظه.'],'Checking model':['AI disabled in cloud demo','الذكاء الاصطناعي معطل في العرض السحابي'],'New AI inspection':['New manual inspection','فحص يدوي جديد'],'Manual management demonstration: AI inference was not performed.':['Manual management demonstration: AI inference was not performed.','عرض إداري يدوي: لم يُجرَ تحليل بالذكاء الاصطناعي.']}
    en=json.loads((root/'frontend/src/locales/en.json').read_text(encoding='utf-8'))
    for lang,index in [('en',0),('ar',1)]:
        p=root/f'frontend/src/locales/{lang}.json';data=json.loads(p.read_text(encoding='utf-8'))
        for key,values in texts.items():data[key]=values[index]
        for key,value in en.items():
            if value.strip() in replacements:data[key]=replacements[value.strip()][index]
        data['demo_assessment']=replacements['Manual management demonstration: AI inference was not performed.'][index]
        p.write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    with (root/'frontend/src/styles.css').open('a',encoding='utf-8') as f:f.write('\n.demo-label{font-size:11px;color:#9a3412;max-width:150px}.notice{padding:12px;background:#fff7ed;color:#9a3412;border-radius:8px}@media(max-width:760px){.demo-label{max-width:90px;font-size:10px}}\n')

if __name__=='__main__':prepare(sys.argv[1])
