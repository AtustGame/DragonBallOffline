"""Doi package/version trong AndroidManifest.xml (AXML) va resources.arsc.
Chi thay chuoi trong string pool + versionCode + ten package cua ARSC package chunk.
"""
import struct
OLD='vn.ngocrong.yanii.debug'
NEW='com.atust.ngocrongoffline'
VNAME='1.0.63'
VCODE=163
def _tr(s):
    if s=='1.0.0':
        return VNAME
    if s==OLD or s.startswith(OLD+'.'):
        return NEW+s[len(OLD):]
    return s
def _pool(data,p):
    typ,hdr,size,sc,st,flags,sstart,sty=struct.unpack_from('<HHIIIII I'.replace(' ',''),data,p)
    if typ!=1:
        raise ValueError('khong phai string pool')
    offs=[struct.unpack_from('<I',data,p+hdr+4*i)[0] for i in range(sc)]
    utf8=bool(flags&0x100)
    ss=[]
    for o in offs:
        q=p+sstart+o
        if utf8:
            for _ in range(2):
                l=data[q];q+=1
                if l&0x80:q+=1
            e=data.index(b'\0',q);ss.append(data[q:e].decode('utf-8'))
        else:
            l=struct.unpack_from('<H',data,q)[0];q+=2
            if l&0x8000:
                l=((l&0x7fff)<<16)|struct.unpack_from('<H',data,q)[0];q+=2
            ss.append(data[q:q+2*l].decode('utf-16le'))
    styles=data[p+sty:p+size] if sty else b''
    soff=[struct.unpack_from('<I',data,p+hdr+4*sc+4*i)[0] for i in range(st)]
    return ss,flags,styles,soff,size
def _enc_len8(n):
    return bytes([n]) if n<0x80 else bytes([0x80|(n>>8),n&0xff])
def _rebuild(ss,flags,styles,soff):
    utf8=bool(flags&0x100);blob=b'';offs=[]
    for s in ss:
        offs.append(len(blob))
        if utf8:
            b=s.encode('utf-8');blob+=_enc_len8(len(s))+_enc_len8(len(b))+b+b'\0'
        else:
            b=s.encode('utf-16le');n=len(s)
            blob+=(struct.pack('<H',n) if n<0x8000 else struct.pack('<HH',0x8000|(n>>16),n&0xffff))+b+b'\0\0'
    while len(blob)%4:blob+=b'\0'
    hdr=28;sstart=hdr+4*len(ss)+4*len(soff)
    sty=sstart+len(blob) if styles else 0
    size=sty+len(styles) if styles else sstart+len(blob)
    out=struct.pack('<HHIIIIII',1,hdr,size,len(ss),len(soff),flags,sstart,sty)
    out+=b''.join(struct.pack('<I',o) for o in offs+soff)+blob+styles
    return out
def _walk(data,start,end):
    out=b'';p=start
    while p+8<=end:
        typ,hdr,size=struct.unpack_from('<HHI',data,p)
        if size<8 or p+size>end:
            out+=data[p:end];return out
        chunk=bytearray(data[p:p+size])
        if typ==1:
            ss,flags,styles,soff,_=_pool(data,p)
            chunk=bytearray(_rebuild([_tr(s) for s in ss],flags,styles,soff))
        elif typ in (2,3,0x200) and 8<=hdr<size:
            if typ==0x200:
                name=bytes(chunk[12:12+256]).decode('utf-16le',errors='ignore').split('\0')[0]
                if name==OLD or name.startswith(OLD+'.'):
                    nn=(NEW+name[len(OLD):]).encode('utf-16le')
                    chunk[12:12+256]=nn+b'\0'*(256-len(nn))
            body=_walk(bytes(chunk),hdr,size)
            chunk=bytearray(chunk[:hdr]+body)
            struct.pack_into('<I',chunk,4,len(chunk))
        out+=chunk;p+=size
    if p<end:out+=data[p:end]
    return out
def patch_arsc(data):
    return _walk(data,0,len(data))
def patch_manifest(data):
    out=bytearray(_walk(data,0,len(data)))
    # string pool la chunk dau tien sau header 8 byte
    ss,_,_,_,psize=_pool(bytes(out),8)
    p=8+psize
    while p+8<=len(out):
        typ,hdr,size=struct.unpack_from('<HHI',out,p)
        if size<8:break
        if typ==0x102 and size>=36:  # start element
            astart,asize,acount=struct.unpack_from('<HHH',out,p+24)
            for i in range(acount):
                a=p+16+astart+i*asize
                name_idx=struct.unpack_from('<I',out,a+4)[0]
                if name_idx<len(ss) and ss[name_idx]=='versionCode':
                    struct.pack_into('<I',out,a+16,VCODE)
        p+=size
    return bytes(out)
