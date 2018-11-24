import sys
import anydbm
import gdbm
import string
import random
from datetime import timedelta

from dogpile.cache import make_region

if len(sys.argv) >= 2 and sys.argv[1] == 'g':
    # simulate dbhash being unavailable
    anydbm._defaultmod = gdbm 
    filename = 'gdbm.dbm'
else:
    filename = 'dbm.dbm'

cr = make_region()
cr.configure('dogpile.cache.dbm', 
             expiration_time=timedelta(seconds=1), 
             arguments={'filename': filename})


@cr.cache_on_arguments(namespace='repro')
def test(i=1):
    return string.letters * i * random.randint(0, 10)

while True:
    test()
    test(5)
    test(500)
    
