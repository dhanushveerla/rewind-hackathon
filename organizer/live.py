"""Generate private live review inputs. Share only the JSON pair and the prompt."""
from copy import deepcopy
from importlib import import_module
from pathlib import Path
import argparse,json
from cases import BUILDS

PROMPTS={
'access':'A session was reopened later in the day. Which earlier reports should still show a finding? Point to one valid report that should remain clear.',
'forecast':'A sales correction has arrived. Which plan can now use it? Predict the selected orders and spend with the same budget.',
'printflow':'A color printer becomes available while a retried job is still printing. Which jobs will be suggested next? Show that the retry has not completed.',
'ledger':'The payout closes five hours later. Predict which records now count, the signed difference and the fee shares.',
}

def live_pair(track,seed):
    _,before,_=BUILDS[track](seed)
    after=deepcopy(before)
    if track=='access':
        before['session_records']=[r for r in before['session_records'] if r['minute']<=22]
        after['reports'].reverse()
    if track=='forecast':
        for q in after['plans']:
            if q['sku']=='Yam' and q['store']=='East':
                q['as_of']=11
    if track=='printflow':
        before['as_of']=6
        after['as_of']=6
        after['printers'].append(dict(id='P3',modes=['Color']))
    if track=='ledger':
        after['payouts'][0]['close']=45
    return before,after

def create(seed,folder):
    def write(path,data):
        path.write_text(json.dumps(data,indent=2)+'\n')
    for track in BUILDS:
        path=folder/track
        path.mkdir(parents=True,exist_ok=True)
        run=import_module('master.'+track).run
        (path/'Prompt.txt').write_text(PROMPTS[track]+'\n')
        for name,case in zip(('before','after'),live_pair(track,seed)):
            write(path/(name+'.json'),case)
            write(path/(name+'-answer.json'),run(case))

if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('seed',type=int)
    parser.add_argument('output',type=Path)
    args=parser.parse_args()
    create(args.seed,args.output)
