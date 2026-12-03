import argparse,json,sys
from API.proof import verify_proof
p=argparse.ArgumentParser(description='Verify an exported SocialDex v2 proof offline; not a timestamp verifier.')
p.add_argument('file'); a=p.parse_args()
try:
    with open(a.file,encoding='utf-8') as f: obj=json.load(f)
    ok=verify_proof(obj['title'],obj['content'],obj['proof'])
except (OSError,ValueError,TypeError,KeyError): ok=False
print('LOCAL INTEGRITY MATCH (not proof of authorship or time)' if ok else 'INVALID OR UNSUPPORTED PROOF')
sys.exit(0 if ok else 1)
