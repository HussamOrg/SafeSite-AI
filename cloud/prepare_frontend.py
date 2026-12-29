"""Apply cloud-only presentation to an isolated build copy, never the original frontend."""
import json
import shutil
import sys
from pathlib import Path

def prepare(root):
    root=Path(root).resolve();source=Path(__file__).resolve().parents[1]
    if root==source and not (root/'.cloud-package').exists():raise RuntimeError('Refusing to modify the local application.')
    src=root/'frontend/src'
    main=src/'main.tsx';code=main.read_text(encoding='utf-8')
    marker='<div className="topbar-right">'
    if code.count(marker)!=1:raise RuntimeError('Frontend integration point changed; review cloud patch.')
    code="import {CloudAccount, CloudHistoryReset} from './cloud-session';\n"+code.replace(marker,marker+'<CloudAccount/>')
    marker='className="settings-save"'
    start=code.index(marker)
    end=code.index('</form>',start)+len('</form>')
    code=code[:end]+'\n      <CloudHistoryReset/>'+code[end:]
    main.write_text(code,encoding='utf-8');shutil.copy2(source/'cloud/frontend-session.tsx',src/'cloud-session.tsx')
    marker='            <div className={`dropzone'
    assert code.count(marker)==1
    code=code.replace(marker, """            <div style={{display:'flex', gap:8, flexWrap:'wrap', marginBottom:12}}>
              {[1,2,3].map(n=><button type="button" key={n} disabled={busy} className="button secondary" onClick={async()=>{
                try {
                  const response=await fetch('/assets/example'+n+'.jpg');
                  if(!response.ok)throw Error();
                  choose(new File([await response.blob()], 'example'+n+'.jpg', {type:'image/jpeg'}));
                } catch {setError(t('connection_error'))}
              }}>{t('demo_sample')} {n}</button>)}
            </div>
"""+marker)
    main.write_text(code,encoding='utf-8')
    changes={
      'demo_sample':['Sample photo','صورة تجريبية'],
      'ui_a_local_yolo_model_detects_people_hardhats_sa_b92a14':['SafeSite V1, fine-tuned from YOLO11n for 30 epochs and running on Railway CPU, detects people, hardhats, safety vests and explicit missing-PPE evidence. A supervisor must review the photograph.','يكتشف نموذج SafeSite V1 الذي دُرّب من YOLO11n لمدة 30 دورة ويعمل على المعالج المركزي في Railway الأشخاص والخوذ والسترات وأدلة غياب معدات الوقاية. يجب أن يراجع المشرف الصورة.'],
      'ui_entrance_gate_safety_checks_generate_observat_1f3062':['SafeSite AI brings photographic PPE evidence, supervisor judgment, corrective actions and management reporting into one academic cloud information system.','يجمع SafeSite AI أدلة معدات الوقاية المصورة وحكم المشرف والإجراءات التصحيحية وتقارير الإدارة في نظام معلومات سحابي أكاديمي واحد.'],
      'ui_photographs_stay_on_this_computer_the_model_d_b118ff':['Photographs are retained on the cloud server. The model does not reliably associate PPE with individual people. Human review is required.','تُحفظ الصور على الخادم السحابي. لا يربط النموذج معدات الوقاية بالأفراد بشكل موثوق. المراجعة البشرية مطلوبة.'],
      'ui_disabled_requirements_do_not_generate_potenti_8df034':['Disabled requirements do not generate new potential findings. All five supported classes remain visible. Model selection is controlled by the server.','لا تنشئ المتطلبات المعطلة نتائج محتملة جديدة. تبقى الفئات الخمس المدعومة ظاهرة. يتحكم الخادم في اختيار النموذج.'],
      'ui_local_workspace_6caab2':['Academic cloud demo','عرض أكاديمي سحابي'],
      'ui_private_processing_on_this_computer_0b1063':['Private access · cloud processing','دخول محمي · معالجة سحابية'],
      'ui_local_data_local_processing_16d384':['Cloud processing and privacy','المعالجة السحابية والخصوصية'],
      'ui_photographs_and_records_stay_on_this_computer_e16acd':['Public visitors have separate workspaces that expire after 24 hours. Signed-in accounts use shared persistent storage.','لكل زائر مساحة مستقلة تنتهي بعد ٢٤ ساعة. تستخدم الحسابات المسجلة تخزيناً مشتركاً دائماً.'],
      'upload_local_note':['Use non-sensitive photos only. Public demo sessions allow five analysis attempts in 24 hours. Photos and records expire with the session.','استخدم صوراً غير حساسة فقط. تتيح الجلسة العامة خمس محاولات تحليل خلال ٢٤ ساعة وتنتهي صلاحية الصور والسجلات بنهاية الجلسة.'],
      'connection_error':['Unable to connect to the demo server. Try again shortly.','تعذر الاتصال بخادم العرض. حاول مجدداً بعد قليل.'],
      'cloud_logout':['Sign out','تسجيل الخروج'],
      'cloud_source':['Corresponding source','الشيفرة المصدرية المقابلة'],
      'history_clear':['Clear Inspection History','مسح سجل عمليات التفتيش'],
      'history_warning':['This will delete all online inspections, detections, violations, reviews, corrective actions and inspection photos, and reset dashboard and reporting totals. A private backup is created before deletion.','سيؤدي هذا إلى حذف جميع عمليات التفتيش والكشوفات والمخالفات والمراجعات والإجراءات التصحيحية وصور التفتيش عبر الإنترنت، وإعادة تعيين إجماليات لوحة المعلومات والتقارير. ستُنشأ نسخة احتياطية خاصة قبل الحذف.'],
      'history_confirm':['Type DELETE to confirm','اكتب DELETE للتأكيد'],
      'history_execute':['Delete inspection history','حذف سجل عمليات التفتيش'],
      'history_cancel':['Cancel','إلغاء'],
      'history_clearing':['Clearing history…','جارٍ مسح السجل…'],
      'history_cleared':['Inspection history cleared. The private backup was saved.','تم مسح سجل عمليات التفتيش وحفظ النسخة الاحتياطية الخاصة.'],
      'history_busy':['An inspection is being analyzed. Try again after it finishes.','يجري تحليل عملية تفتيش. حاول مجدداً بعد انتهاء التحليل.'],
      'history_failed':['The reset failed before any records were deleted. Check server storage and try again.','تعذرت إعادة التعيين قبل حذف أي سجلات. تحقق من مساحة التخزين وحاول مجدداً.'],
      'history_photo_cleanup':['Records were cleared and backed up, but some photos could not be removed. Check server storage and retry the cleanup by clearing history again.','تم مسح السجلات وحفظ نسخة احتياطية منها، لكن تعذر حذف بعض الصور. تحقق من التخزين وأعد مسح السجل لإكمال تنظيف الصور.'],
      'history_connection':['Connection interrupted. Check inspection history before retrying.','انقطع الاتصال. تحقق من سجل عمليات التفتيش قبل إعادة المحاولة.'],
      'cloud_pending_model':['Loading SafeSite V1','جارٍ تحميل SafeSite V1'],
      'cloud_attribution':['Model and dataset attribution','نسب النموذج ومجموعة البيانات'],
      'cloud_attribution_text':['SafeSite V1: YOLO11n fine-tuned on Construction Site Safety v27 by Roboflow Universe Projects (publisher-listed CC BY 4.0). Ultralytics software and base weights use AGPL-3.0 or separately agreed Enterprise terms. See the project licensing records for upstream restrictions. No publisher endorsement is implied.','SafeSite V1: نموذج YOLO11n دُرّب تدريباً إضافياً على Construction Site Safety v27 من Roboflow Universe Projects (بترخيص CC BY 4.0 حسب الناشر). تخضع برمجيات Ultralytics والأوزان الأساسية لترخيص AGPL-3.0 أو اتفاقية Enterprise مستقلة. راجع سجلات ترخيص المشروع للقيود الأصلية. لا يعني ذلك تأييد الناشر للمشروع.'],
    }
    code=main.read_text(encoding='utf-8')
    credit='<h3>{t("cloud_attribution")}</h3><p>{t("cloud_attribution_text")}</p><p><a href="https://universe.roboflow.com/roboflow-universe-projects/construction-site-safety/dataset/27" target="_blank" rel="noopener noreferrer">Roboflow · Construction Site Safety v27</a> · <a href="https://creativecommons.org/licenses/by/4.0/" target="_blank" rel="noopener noreferrer">CC BY 4.0</a></p>'
    marker='<p>{t("ui_photographs_and_records_stay_on_this_computer_e16acd")}</p>'
    if code.count(marker)!=1:raise RuntimeError('Cloud attribution integration point changed.')
    code=code.replace(marker,marker+credit).replace('tv("AI ready · CPU")','"SafeSite V1 · CPU"').replace('tv("Checking model")','t("cloud_pending_model")')
    main.write_text(code,encoding='utf-8')
    for language,index in [('en',0),('ar',1)]:
        path=src/f'locales/{language}.json';data=json.loads(path.read_text(encoding='utf-8'))
        for key,values in changes.items():data[key]=values[index]
        path.write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    with (src/'styles.css').open('a',encoding='utf-8') as file:file.write('\n.cloud-account{display:flex;align-items:center;gap:8px;font-size:12px}.cloud-account .button{padding:6px 10px;font-size:12px}.cloud-account a{text-decoration:underline}.cloud-account bdi{color:var(--muted)}@media(max-width:760px){.cloud-account bdi{display:none}.topbar .local-status{display:none}.topbar-right{gap:6px}}\n')

if __name__=='__main__':prepare(sys.argv[1])
