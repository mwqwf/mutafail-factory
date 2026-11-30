import sys, pathlib, json, base64
sys.path.insert(0,'tools')
import voice_lab as v
v.JUDGE_MODELS=['gemini-3.5-flash','gemini-flash-latest','gemini-pro-latest']
parts=[{'text':'استمع للمقطعين وسجّل حرفيًا ما تسمعه بالفصحى، بما فيه الأخطاء المسموعة حتى لو شابهت عبارة تاريخية مشهورة. في الملف الأول تلي اسم القائل كلمتان متقاربتان، ركز على ترتيب آخر حرفين من جذر هاتين الكلمتين ووضوح الاسم قبلهما. لا تُصحّح اعتماداً على السياق. أعد JSON بمفاتيح heard_quote وheard_action وconsonants وclarity.'}]
for f in ['quote','action']:
 parts.append({'inlineData':{'mimeType':'audio/wav','data':base64.b64encode(pathlib.Path('/tmp/'+f+'.wav').read_bytes()).decode()}})
j=v.Judge(v.keys_from('/tmp/vkeys')).ask(parts,tries=2)
if not j:sys.exit('No auditory assessment')
print('AR_QA '+json.dumps(j,ensure_ascii=False))
