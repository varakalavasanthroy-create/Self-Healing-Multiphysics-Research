from pathlib import Path
p=Path(__file__).with_name('build_manuscript.py');s=p.read_text(encoding='utf-8-sig')
try:s=s.encode('cp1252').decode('utf8')
except UnicodeError:
 # Windows legacy decoding maps undefined CP1252 bytes to identical control codes.
 b=bytearray()
 for c in s:
  try:b.extend(c.encode('cp1252'))
  except UnicodeEncodeError:
   if ord(c)<=255:b.append(ord(c))
   else:raise
 s=b.decode('utf8')
p.write_text(s,encoding='utf8')
print('Restored UTF-8 source')
