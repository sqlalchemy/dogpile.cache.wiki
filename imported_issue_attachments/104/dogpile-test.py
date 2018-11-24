#!/usr/bin/env python

useMutexLock = False

import os, sys
import time
from datetime import datetime, timedelta

import dogpile.cache
print(dogpile.cache.__version__)

from dogpile.cache import make_region
from dogpile.core.readwrite_lock import ReadWriteMutex
from dogpile.cache.backends.file import AbstractFileLock

timeFormat = "%H:%M:%S"
cacheExpireTime = timedelta(seconds=5)
tooOld = timedelta(seconds=10)
wayTooOld = timedelta(seconds=30)


curDir = os.path.realpath('./')
cacheDir = os.path.join(curDir, 'cache')
if not os.path.exists(cacheDir):
    os.mkdir(cacheDir)

cacheFile = os.path.join(cacheDir, 'cache.dbm')    

class MutexLock(AbstractFileLock):
    def __init__(self, filename):
        self.mutex = ReadWriteMutex()

    def acquire_read_lock(self, wait):
        ret = self.mutex.acquire_read_lock(wait)
        return wait or ret

    def acquire_write_lock(self, wait):
        ret = self.mutex.acquire_write_lock(wait)
        return wait or ret

    def release_read_lock(self):
        return self.mutex.release_read_lock()

    def release_write_lock(self):
        return self.mutex.release_write_lock()


cacheArgs = {'filename': cacheFile}

if useMutexLock:
    cacheArgs['lock_factory'] = MutexLock

region = make_region()
region.configure('dogpile.cache.dbm', 
                 expiration_time=cacheExpireTime,
                 arguments=cacheArgs)
    


@region.cache_on_arguments()
def test():
    return datetime.now()


prev = test()

while True:
    dt = test()
    now = datetime.now()
    if dt != prev:
        prev = dt
    elif (now - dt) > tooOld:
        msg = "Stale Cache: cache has: {} but now is {}".format(dt.strftime(timeFormat), now.strftime(timeFormat))
        print(msg)
        if (now - dt) > wayTooOld:
            raise RuntimeError(msg)
    
