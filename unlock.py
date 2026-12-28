"""سازندهٔ کودو: یدیر أقفال Firebase (kodo-lock) بمفتاح خدمة يتجاوز قواعد الأمان.
list = عرض الكل، unlock = فتح (id أو all)، lock = قفل id برسالة.
مفتاح الخدمة يُقرأ من متغيّر البيئة SA (JSON)."""
import os, sys, json
import firebase_admin
from firebase_admin import credentials, firestore

action = sys.argv[1]
target = sys.argv[2] if len(sys.argv) > 2 else ""
message = sys.argv[3] if len(sys.argv) > 3 else ""

# strict=False: يسمح بأسطر جديدة حقيقية داخل private_key
sa = json.loads(os.environ["SA"], strict=False)
# فحص سريع للمصادقة (يفشل بثوانٍ بدل انتظار 300 ثانية)
from google.oauth2 import service_account
from google.auth.transport.requests import Request as _Req
try:
    _c = service_account.Credentials.from_service_account_info(sa, scopes=["https://www.googleapis.com/auth/cloud-platform"])
    _c.refresh(_Req())
except Exception as e:
    print("::error::کلید سرویس رد شد:", str(e)[:300])
    print("اگر «account not found» است: کلید تازه است و هنوز منتشر نشده — چند دقیقه صبر کن و دوباره بزن، یا یک کلید تازه بساز.")
    sys.exit(1)
firebase_admin.initialize_app(credentials.Certificate(sa))
col = firestore.client().collection("locks")

def rowtext(doc):
    d = doc.to_dict() or {}
    return f"- `{doc.id}` — {d.get('name','?')} — {'🔒 قفل' if d.get('locked') else '🔓 باز'} — {d.get('message','')}"

if action == "list":
    docs = list(col.stream())
    print("## همهٔ قفل‌ها (" + str(len(docs)) + ")")
    print("\n".join(rowtext(d) for d in docs) if docs else "هیچ قفلی ثبت نشده.")
elif action == "unlock":
    if target == "all":
        n = 0
        for doc in col.stream():
            doc.reference.update({"locked": False, "message": ""}); n += 1
        print(f"همهٔ برنامه‌ها باز شدند ✅ ({n})")
    else:
        col.document(target).update({"locked": False, "message": ""})
        print(f"`{target}` باز شد ✅")
elif action == "lock":
    col.document(target).update({"locked": True, "message": message})
    print(f"`{target}` قفل شد 🔒")
elif action == "delete":
    if target == "all":
        n=0
        for doc in col.stream():
            doc.reference.delete(); n+=1
        print(f"همهٔ قفل‌ها حذف شدند 🗑️ ({n})")
    else:
        col.document(target).delete()
        print(f"`{target}` حذف شد 🗑️")
else:
    print("action نامعتبر"); sys.exit(1)
