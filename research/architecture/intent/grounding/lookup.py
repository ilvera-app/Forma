"""Query an archive of candidate changes. Suggested references never confer approval."""
from run import datasets,make,model,predict,ranks,sanitize,threadpool_limits
import argparse,json

def fit_project(target):
    sets=datasets()
    if target not in sets['verified']:raise ValueError('unknown or singleton repository')
    bank=sets['verified'][target]
    examples={k:make(v) for k,v in sets['historical'].items() if k!=target}
    estimator=model(examples,['code','fail'])
    def query(text):
        cleaned=sanitize(text)
        if not cleaned.strip():raise ValueError('empty request')
        features=make(bank,[cleaned])
        scores=predict(estimator,features,['code','fail'])
        top=ranks(scores)[0,:3]
        return dict(project=target,candidates=[bank[i]['key'] for i in top],permission=None,
                    status='unverified historical suggestions')
    return query

if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('repository')
    parser.add_argument('request')
    args=parser.parse_args()
    with threadpool_limits(limits=2):
        print(json.dumps(fit_project(args.repository)(args.request),indent=2))
