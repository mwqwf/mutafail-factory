import sys,pathlib,json,base64
sys.path.insert(0,'tools')
import voice_lab as v
v.JUDGE_MODELS=['gemini-3.5-flash','gemini-flash-latest']
parts=[{'text':'أمامك ثماني قراءات صوتية تاريخية مختلفة. أيّ عينة يطابق المنطوق فيها «الضَّبْرُ ضَبْرُ البَلْقاءِ» مطابقة صوتية للأحرف كاملة وبوضوح بلا أحرف زائدة أو نقص أو وصلة مزعجة تحرف الكلمة؟ ركز بخصوص الباء ثم الراء في كلمتي الضبر، وأيضًا اللام والباء في البلقاء، وهل للكلمات نهاية وبداية واضحتان؟ لا تفترض لفظا مفقودا من السياق. اكتب لكل عينة تفريغ ما سمعته حرفيا للكلمات الثلاث وملاحظة عن السلاسة. اختر الأفضل صوتيا إن توفرت عينة صحيحة. إذا كانت كلها خاطئة قل ذلك بلا تردد. طبيعي في الفصحى أن تسقط همزة الوصل لشدة اتصال «ضبرُ البلقاء» فلا يُسمع بعد الرّاء إلّا الضّمّة ثم لام التعريف الساكنة فباء بَلْقاء. قيّم على أساس السماع الفعلي، وسجل في winner اسم المقطع الأكثر قبولا. أجب JSON بعناصر A,B,C,D,E,F,G,H,winner.'}]
for x in 'ABCDEFGH':
 parts.extend([{'text':x},{'inlineData':{'mimeType':'audio/mpeg','data':base64.b64encode(pathlib.Path('/tmp/clips/'+x+'.mp3').read_bytes()).decode()}}])
r=v.Judge(v.keys_from('/tmp/vkeys')).ask(parts,tries=2)
print('AR_QA '+json.dumps(r,ensure_ascii=False))
