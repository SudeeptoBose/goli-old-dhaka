import sys;from PIL import Image
fs=sys.argv[3:];n=int(sys.argv[2]);I=[Image.open(f) for f in fs];w,h=I[0].size;o=Image.new('RGB',(w*n,h*((len(I)+n-1)//n)))
for i,x in enumerate(I):o.paste(x,(i%n*w,i//n*h))
o.save(sys.argv[1],quality=85)
