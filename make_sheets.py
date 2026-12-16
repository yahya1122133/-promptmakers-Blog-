from library_data import lessons,sheets,Path
from reportlab.pdfgen.canvas import Canvas
from reportlab.lib.utils import simpleSplit
folder=Path('dist/cheat-sheets')
for k,(slug,title,intro,nums) in enumerate(sheets,1):
 c=Canvas(str(folder/(slug+'.pdf')),pagesize=(595,842),invariant=1)
 c.setTitle(title+' | Promptmakers')
 def label(x,y,s,size=12,font='Helvetica',ink='#143f35'):
  c.setFillColor(ink);c.setFont(font,size);c.drawString(x,y,s)
 def block(y,s,font='Helvetica',size=12):
  for line in simpleSplit(s,font,size,475):
   label(58,y,line,size,font);y-=16
  return y
 c.setFillColor('#123d35');c.rect(0,690,595,152,fill=1,stroke=0)
 label(42,799,'PROMPTMAKERS    /    FIELD NOTES                                      0%d   OF   06'%k,12,'Helvetica-Bold','#cbfb75')
 label(42,748,title,32,'Helvetica-Bold','#ffffff')
 label(42,716,intro,13,'Helvetica','#ffffff')
 for i,n in enumerate(nums):
  _,name,start,prompt,check=lessons[n-1]
  y=648-i*196
  label(42,y,'0%d    %s'%(i+1,name),16,'Helvetica-Bold')
  y2=block(y-23,start)
  c.setFillColor('#edf5ed');c.roundRect(42,y2-67,510,76,7,fill=1,stroke=0)
  bottom=block(y2-9,prompt,'Helvetica',12)
  assert bottom>=y2-76
  assert block(y2-86,'Check   /   '+check,'Helvetica-Oblique',11)>y-191
 label(42,42,'blog.promptmakers.app/resources/',11,'Helvetica-Bold')
 label(335,42,'Replace brackets with your own details.',11)
 c.linkURL('https://blog.promptmakers.app/resources/',(42,36,280,56))
 c.save()
