import argparse
import atexit
from .repository import DemoShelter, MongoShelter
from .dashboard import create_app

def main():
    parser=argparse.ArgumentParser(description="Read-only shelter candidate dashboard; default mode uses synthetic data.")
    mode=parser.add_mutually_exclusive_group()
    mode.add_argument('--demo',action='store_true',help='Use synthetic records without a database (default).')
    mode.add_argument('--mongo',action='store_true',help='Read the explicitly configured MONGODB_URI collection.')
    parser.add_argument('--host',default='127.0.0.1')
    parser.add_argument('--port',type=int,default=8050)
    args=parser.parse_args()
    if not 1<=args.port<=65535: parser.error('Port must be 1–65535.')
    repository=None
    try:
        repository=MongoShelter.from_env() if args.mongo else DemoShelter()
        app=create_app(repository,demo=not args.mongo)
    except Exception:
        if repository: repository.close()
        parser.exit(1,'Dashboard startup failed. Check source records and MongoDB settings; credentials were not printed.\n')
    atexit.register(repository.close)
    app.run(host=args.host,port=args.port,debug=False)
if __name__=='__main__': main()
