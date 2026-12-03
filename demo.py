from API.proof import create_proof,verify_proof
import json
from pathlib import Path
obj={'title':'Synthetic purchase order','content':'Demo order: 12 widgets. No real data.'}
obj['proof']=create_proof(obj['title'],obj['content'])
assert verify_proof(obj['title'],obj['content'],obj['proof'])
assert not verify_proof(obj['title'],obj['content']+' altered',obj['proof'])
assert not verify_proof('Changed title',obj['content'],obj['proof'])
Path('proof-export-demo.json').write_text(json.dumps(obj,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print('Local proof: MATCH; altered body/title: REJECTED. Synthetic export: proof-export-demo.json')
