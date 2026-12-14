import gzip,sys
with gzip.open(sys.argv[1]) as f:
    for line in f:
        if line[6:8] not in (b' 1', b' 2', b' 3'):continue
        if b'FNCM' in line[34:43]:raise ValueError('Found call sign')
        try:
            if -2600<=int(line[12:17])<=-2000 and 4700<=int(line[17:23])<=5600:
                sys.stdout.buffer.write(line[:43]+b'\n')
        except ValueError:continue
