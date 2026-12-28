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
pk = sa.get("private_key", "")
print(f"::notice::project={sa.get('project_id')} email={sa.get('client_email')} key_id={sa.get('private_key_id','')[:10]} pem_start={pk[:27]!r} pem_ok={pk.strip().endswith('-----END PRIVATE KEY-----')}")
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
else:
    print("action نامعتبر"); sys.exit(1)
